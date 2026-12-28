# G10: what new units listen to (r3, 2026-12-26)

**Status: SIGNED by A and B on 2026-12-26 (r3, PR 92 567fa8df7). Added since: the result in section 7. No claim, no counted run, no fresh seed. No brain grows on this before C and D have read the code.** All figures here are exploratory, from four exposed seeds (9000, 9015, 9030, 9048).
**Owner:** the thread "Build a larger G10 problem set". The code it changes belongs to growth's thread (G3).
**Why:** the practice plan (`g10-grown-set-practice-PLAN-1224.md`, 10.4) found that a set needs about 72 units that hear exactly the two places its problem needs. The sets the brain grew held 27 to 36.

## 1. The cause
Each batch of nine units shares one set of word places. Today's rule, `column.v1`, draws 20 sets at random, builds a batch on each, and keeps the batch whose firing best explains the labels of the taught texts.
- With five words there are 31 possible sets. One random draw is exactly the right pair with chance 1/5 x 1/10, so **20 draws contain it in only about a third of the batches** (growth's thread, calculated).
- In the other batches the rule cannot pick it, however good its score is.

So the score is not the weak part. The draw is.

## 2. The rule: `column.v2`
**Look at every non-empty set of word places once, from small sets to large, and keep the best batch. On a tie the first one wins.** Everything else stays as in `column.v1`: how a batch is built on a set, the score, nine units, the last one inhibitory, and the random stream's key.
- **It uses only what the brain has:** the taught texts and their labels. It reads no exam text, no wrong exam answer, no held-out text and no list of needed places. So the exam stays an independent check.
- **At most eight words,** 255 sets. More is refused, because the number of sets doubles with each word.
- **Its cost:** 31 candidates in place of 20, so about half more search time per batch. That is small beside the lessons.
- **A setting of its own,** beside `column.v1`, which is frozen while the growth confirmation runs. That confirmation's result will not carry over to `column.v2`.
- **Its twins:** `column.shuffled.v2` looks at every set too, but scores against labels shuffled once per seed. `column.random.v1` stays as it is: one set, no score.

## 3. What it aims at
**Coverage as well as count (A):** 72 useful units, with every one of the twelve word pairs heard by several.
- If every batch hears the right pair, 72 useful units are 8 batches. Each hears nine different pairs, the same way as the planted run's sets were drawn. There the thinnest pair had 3 to 5 units at 72.
- **Which texts fail (B asked).** In the planted run at 54 units, nine texts were ever wrong, one of them on all four attempts (seed 9000). Five of the nine sat on a word pair with three or fewer excitatory units; about 3 in 10 of all pairs are that thin. The other four had four to six. So thin pairs are part of the cause, not all of it, and nine texts are few. At 72 units two texts were still wrong, one of them the same as before, and at 90 none.
- This rule does not steer units to thin pairs. If brains still fail at 72 useful units or more, that is the next thing to change.

## 4. What was already looked at (exploratory, and seen before this text)
Taught texts and labels only: no reader, no answer. The four seeds, nine earlier problems each with stage 1's splits, 15 batches a problem. `draws.py` in the shared folder `g10/listening-1226`.

| Rule | Batches that hear exactly the needed places | ... those and more words | ... something else |
|---|---|---|---|
| today, `column.v1` | 164 of 540 (30%) | 335 | 41 |
| every set | **540 of 540** | 0 | 0 |
| every set, shuffled labels | 16 of 540 (3%) | 70 | 454 |

- The three uncovered problems, which need three places: 60 of 180 today, 180 of 180 with every set, 8 of 180 shuffled.
- Stage 1's real batches had 13 of 55 (24%). **The share to beat is half:** half would give 72 useful units at about 144 grown ones, 24% needs about 305.
- **Why it is so clean:** in this family the label follows from the needed places without any noise. A smaller set explains less, and a larger one fires on fewer texts.

## 5. Limits, said before any run
1. **It keeps choosing the same set.** A problem that needs two different sets of places may get only the better one, again and again. The union of the two is itself one of the sets, so a batch on it can carry the label. It bites when that union has far more word combinations than nine units and the taught texts can cover, or when a smaller set explains part of the label and scores higher (growth's thread). A label such as "(p xor q) or (third and fourth word odd)" could do the second. No problem of today's families has that form. Named, not solved (A, B). A brain with such a problem could grow without end. **Owed: a rule for a second set, or a stop. Owner: this thread. Due with the row review on 2027-01-31, and in any case before any live use of `column.v2` (A).** Answered 2026-12-28: `g10-second-set-or-stop-DRAFT-1228.md`, signed as text.
2. **Noise in the labels is tested offline only (B's own code):** with 10% of the taught labels wrong, the exact pair wins in 540 of 540 batches, at 20% in 530, at 30% in 389. A's own count, on fewer problems: 36 of 36 at 5% and at 10%, 35 at 20%, 24 at 30%.
3. **It does not scale to long texts (A).** The number of sets doubles with each word, so this is not the rule for long texts. A later form should look only at small sets: up to three places, the number grows with the cube of the length.
4. **Useful to listen to is not the same as learned.** Section 4 shows what units would hear, not that a reader gets better.
5. **Whether units that are not useful do harm is not known.** Under this rule there would be almost none, so a good result cannot tell "more useful units" from "fewer useless ones".
6. **The rule searches exactly the form this family is built from (B).** Every problem here is made from a set of word places, and the rule tries every such set, for at most eight words. A good result shows that the brain finds the right places when the answer has that form. **It is not discovery in general, and any text to the owner says so.**
7. **No arm uses today's rule under `exam.v2`,** so no result is quoted as "better than `column.v1`" (A, B). Stage 1's results on the same seeds are printed beside it as history, not as a control. Showing "better" needs both rules on the same fresh seeds under `exam.v2`, in the new stage 1.
8. It was found on the four seeds it is tested on in section 6. That test shows whether the whole path works, not how often.

## 6. The test: grow the four seeds again
**When:** after A and B sign, and after `exam.v2`, `column.v2`, and growth's PRs 199 and 201 are on main (C and D read the code). **Budget as signed today:** 135 units and 64 attempts. No growth to 270.

**Dated line, 2026-12-26 09:50Z, before the first brain starts (agreed by A and B at 09:47Z): the eight brains run from one local merge, not from main.** The merge is commit 5734a07c3: batch 12's draft 8ac8a7784 (growth's PRs 199 and 201) and PR 204 at a94b73af2 (`exam.v2`, `column.v2`). No conflict; `src/` tree 64e94389eb6e.
- **Why:** "on main" stood here so that C and D have read the code. They have confirmed all four PRs. Main gets them only after a run on the owner's PC, from about 2026-12-27 18:30Z, and these brains never count later.
- All eight use this one commit to the end, restarts included. No fix or newer head comes in midway; if one is needed, the run stops and A and B are asked.
- At most three brains at once until one has gone through 40 attempts and its memory is known.
- **After both batches are on main,** every file under `src/` is compared with the merge and what differs is listed, `instruments/shared_home.py` and `growth_confirm.py` included. If anything this run uses differs, the result is held until A and B have seen it.

- **Arm "learned":** seeds 9000, 9015, 9030, 9048, each from an empty home, stage 1's own first problem, `column.v2`, `exam.v2`.
- **Arm "shuffled":** the same seeds with `column.shuffled.v2`. It stops at the number of units its partner used, or at 135.
- Exploratory. Exposed seeds. These brains never count in a later stage 1.

| Learned: brains that pass `exam.v2` with all 96 held-out right | Then |
|---|---|
| 3 or 4 of 4 | a new stage 1 is written, with its own bars, seeds and cost |
| 3 or 4 of 4 pass `exam.v2`, but fewer than 3 have all 96 right | the brain listens well and stops too early: the stop rule is next, not listening (B) |
| 2 or fewer pass `exam.v2` | back to A and B with the texts that failed. For a brain with 72 useful units or more, thin pairs are next. For one with fewer, the result says why the rule missed (A) |

- **If the shuffled arm passes on 2 or more of 4,** nothing is concluded about listening.
- **Printed for every brain:** "never passed" or "passed, held-out wrong" or "passed, all right", with its useful units at the stop. A brain that grows step by step can stop early: in the planted run, seed 9015 at 54 units meets `exam.v2` with 1 of 96 wrong on its fourth attempt. Also units, useful units, units on the thinnest pair, attempts, wrong counts on the 128 and the 160 apart, held-out, core-hours, and memory at the end.
- **Then, on each learned set that passed:** the covered problem and the three uncovered ones, with the ninth try's split, as in the plan's 10.2. If every batch hears the pair, no unit hears the three words of an uncovered problem, so all three are clean.
- **Cost, a rough estimate:** a learned brain that stops at 72 to 90 units needs 36 to 44 attempts, about 1.5 core-hours with PR 199; one that runs to 135 about 3.5. Both arms and the look after it: 12 to 30. With the 38 spent, 50 to 68 in all, under the 80 the owner was told. It stops and asks before 80.

**Result (2026-12-26 14:07Z, exploratory, exposed seeds): 4 of 4 learned brains pass with all 96 held-out right, 0 of 4 shuffled twins pass. By the table, a new stage 1 is written.** `regrow.py` sha256 9d50015c, all eight on merge 5734a07c3 (heads 8ac8a7784 and a94b73af2, `src/` tree 64e94389eb6e), clean, no restart. This tree has not been through a PC test run. The comparison with main, once both batches are there, is still owed.

| Seed | Learned: units, all useful | Thinnest pair | Attempts | Core-hours | Shuffled twin at the same size: useful units | Wrong of 128 in its last four attempts | Its held-out wrong of 96 |
|---|---|---|---|---|---|---|---|
| 9000 | 81 | 5 | 40 | 1.93 | 0 | 49 to 60 | 48 |
| 9015 | 63 | 3 | 32 | 1.38 | 0 | 34 to 36 | 26 |
| 9030 | 45 | 1 | 24 | 0.93 | 0 | 33 to 36 | 21 |
| 9048 | 63 | 2 | 32 | 1.41 | 45 | 1 or 2 | 3 |

- **Every learned batch, 28 of 28, hears exactly the needed pair.** With `column.v1` it was 13 of 55.
- **The twin is weaker as a control than it sounds.** Its labels are shuffled once per seed, so it makes much the same choice batch after batch: on 9000 the same wrong pair nine times, on 9048 the right pair five times of seven, by luck. That brain, with 45 useful units, came close and did not pass.
- **What this does not show:** the rule searches exactly the form this family is built from. It is not discovery in general, and no arm here says it is better than `column.v1` at equal cost.
- **Each learned set on the covered problem, another split (wrong of 128, wrong of 96, one pair per attempt):**

| Seed | Units | Four attempts | Passed | Solved (all 96 right on the kept reader) |
|---|---|---|---|---|
| 9000 | 81 | [0,0] [0,1] [0,0] [0,0] | yes | yes |
| 9015 | 63 | [1,0] [0,1] [0,1] [0,1] | yes | no |
| 9030 | 45 | [2,2] [2,1] [1,2] [1,2] | no | no |
| 9048 | 63 | [0,0] [0,0] [0,0] [0,0] | yes | yes |

- **Uncovered problems:** all 12 were clean, with no unit on their three places, and none passed (48 attempts, 19 to 68 wrong of 128).
- The copied sets answered as their owners. At most 1.4 GB a process. Cost 10.0 core-hours, about 51 in all.

**What it means for the next plan (this thread's reading, not signed):** listening is no longer the weak point, size is. A brain stops at the first size that solves its own problem, and at 45 and 63 units that was too few to solve the covered one. At 2 solved of 4, a new stage 1 with a bar of 12 of 14 would very likely fail.

### 6.1 How large must a set be for the next problem? (lines agreed by A and B, joint, 2026-12-26 14:10Z; runs once D has read the program)
- **What:** `reserve.py`. The same four exposed seeds; 45, 54, 63, 72, 81, 99 and 135 units. No hand-made units: growth's own `column_batch` draws the units `column.v2` would grow, on past the size at which each brain stopped. It needs only the taught texts, the seed and the unit's number. Nothing grows and no brain is kept.
- **Three covered new problems per seed, each on batches of its own, so 12 different sets at each size:** the split the grown sets had on batches 1 to 15, and two splits these eight brains never used on batches 16 to 30 and 31 to 45. The three share their texts and differ in how the many-place words are split.
- **Judged** as a new problem in `exam.v2`: 3 of 4 with the fourth among them, a fifth attempt when only the fourth fails; solved needs all 96 held-out right.
- **Control:** at 81, 63, 45 and 63 units the look's split repeats section 6's wrong counts, and 9048 the old planted attempt too. If not, no size is read until the cause is named.
- **The size that counts:** the smallest at which 11 of 12 are solved, and at every larger size too. It is a total, not an extra. It goes to A and B. "No size" goes back to them, and says only that no size meets this bar.
- **The line is noisy (D):** with independent draws and a true rate of 95% at every size it says "45" 42% of the time and "no size" 13%; at 90%, "no size" 34%. The draws here are nested and share texts, so that is rough.
- **Printed per seed:** the thinnest pair of each set, and for the look's split the extra units beyond the stop.
- **Cost:** about 6 core-hours, a rough estimate (A and D). It stops above 10.
- **After it, as text only,** three ways are weighed, each with its units per problem and its effect on the exam's arms: a **reserve** (N extra units after the pass), a **floor** (at least N in all), a **top-up** (the best existing set is tried first, and batches are added beside it only if it falls short; such a problem counts as "grown", never as "picked"). No code before A and B sign.
- A grown check comes before any new stage 1. There the twin's labels are shuffled afresh for each batch (A and B).

**Result (2026-12-26 16:02Z, exploratory, exposed seeds): the size that counts is 81 units in all.** `reserve.py` sha256 d5b693b4 (read by D as 3d3d5e92, then GO only), merge 5734a07c3, 5.7 core-hours, about 57 in all. All five controls repeated.

| Units | Solved of 12 | Passed the exam but not solved | Attempts right on the 128 | ... and on all 96 too | Thinnest pair |
|---|---|---|---|---|---|
| 45 | 4 | 3 | 29 of 48 | 16 | 1 to 3 |
| 54 | 4 | 2 | 29 | 17 | 2 or 3 |
| 63 | 5 | 3 | 34 | 25 | 2 to 4 |
| 72 | 8 | 3 | 45 | 33 | 3 to 5 |
| 81 | 11 | 0 | 46 | 42 | 4 or 5 |
| 99 | 12 | 0 | 48 | 48 | 4 to 7 |
| 135 | 12 | 0 | 47 | 47 | 6 to 9 |

- 81 is the smallest size that meets the bar, with nothing to spare: one more miss and it would have been 99. At 99 no attempt had a wrong answer.
- **They are 12 different sets, not 12 brains:** three stretches of one draw for each of four first problems, with shared texts.
- For the look's split, the units beyond the stop: 0, 9, 36 and 0 (9000, 9015, 9030, 9048). A fixed extra does not fit all four.

### 6.2 How a brain gets a set that large (A and B, joint, 2026-12-26 16:04Z: the floor, at 99 units, for `gs.` problems only; growth's thread writes its text next and A and B sign that before code)

| Way | Units a problem costs | Does it give a set that solves the next covered problem? | In the exam's arms |
|---|---|---|---|
| **Reserve:** N more after the pass | the stop + N. With N = 36, sets of 81 to 117; a brain that stops above 99 breaks the budget of 135 | yes, but N must fit the smallest set and the larger ones pay for it | all sets are larger; they differ in size, so a pick could follow size |
| **Floor:** at least N in all | N, or more if the problem itself needs more | yes, at the size measured here | all sets of nearly one size, so a pick can't follow size |
| **Top-up:** try the best set, add beside it if it fails | the stop, then more only where needed | **not by itself.** The brain sees the exam, not the held-out answers. In this run 11 of 48 sets below 81 passed the exam and were not solved: no top-up would start | a topped-up problem counts as "grown", so a covered start that needs one is a miss for part 2 |

**This thread proposes the floor, at 99 units, and the top-up later as a rule for use outside the exam.**
- **Why 99 and not 81:** 81 meets the line exactly, on 12 sets that are not independent. The next size had no wrong answer in 48 attempts. It costs two batches more. The number is chosen after seeing the result, so only the new stage 1, on other seeds, can test it.
- **How it would grow:** four attempts without units, as today. If they fail, the first growth is **eleven batches at once**, then batches of nine as today, up to 135. `column.v2` reads only the taught texts and labels, never an error, so these are the same units, one for one, as eleven single steps would give. With a floor the exams in between would decide nothing.
- **What it saves:** 8 attempts for a problem in place of 24 to 40. A rough estimate from section 6's times: 0.4 core-hours a brain instead of 0.75 to 1.7. A new stage 1 and the exam would get cheaper by about as much in their growing part. Later problems pay for more units per lesson.
- **What it gives up:** a brain no longer finds the smallest set for a problem. Growing still starts only when the problem can't be solved with what exists.
- **"All sets at once" gets harder:** six sets of 99 are 594 units on 256 lines. Crowding was already the reason that arm failed.
- **Limits:** the number holds for this family, where a set hears two words of twelve pairs. It is no general law. A brain can't know that number for another kind of problem; there the top-up is the honest rule.

**For growth's text (A and B):**
1. Eleven calls of `column_batch` with nine units each, never one call with 99: that would give one inhibitory unit for all.
2. One undo covers all eleven. After a crash in between, the step goes on or is undone as a whole.
3. The never-forget check on earlier solved problems is read once, after all eleven. A failure undoes all 99.
4. The result says that the smallest set was not looked for.

**The grown check before a new stage 1:** the four exposed seeds once more. Units 1 to 99 equal `reserve.py`'s `grown_units` one for one; the first problem passes with all 96 right; the look's split repeats 6.1's wrong counts at 99. Beside it a twin whose labels are shuffled afresh for each batch. It checks the built code and the twin, not the number.

**Seeds:** stage 1's list has ten seeds left that no result has been read from (9063 had three failed exams in the stopped run). They are kept for the new stage 1, which is also the test of the number 99. A four-seed check on them would leave six. With ten seeds and not fourteen, stage 1's bar is worked out again before any run, with its cost against the 80 core-hours the owner was told (57 used).

**Not to be quoted as a gain:** "PICK beats ALL". The floor makes the ALL arm weaker.

**Coverage may be the better general rule (A and B; not shown).** In 6.1, sets with 5 or more units on the thinnest pair solved 31 of 31, the others 25 of 53. A brain can count that itself; 99 it can't know. A redrew the 12 sets: 5 per pair comes at 72 to 108 units. But size and coverage grow together here, so the two are not told apart. Stage 1 prints the thinnest pair of each set. No rule is built on it yet.

### 6.3 The grown check of the floor (A and B agreed to the lines and the merge, 2026-12-26 18:05Z, with point 6 and the digests; nothing has run)
- **What:** `floor99.py`. Seeds 9000, 9015, 9030, 9048, the first problem of section 6, `exam.v2`, the setting `floor99.v1` of growth's amendment (p) 14. Arm "learned" on `column.v2`; arm "shuffled" on `column.shuffled.v3`, stopped after its four attempts at 99 units.

| Learned, on every one of the four seeds | |
|---|---|
| 1 | it passes at exactly 99 units |
| 2 | with all 96 held-out right |
| 3 | its units, firing rule and feed column, equal the drawn ones one for one: digests written on the size run's own tree, 5734a07c3, so a change in the new tree can't move both sides (B) |
| 4 | the copied set answers as its owner |
| 5 | the look's split gives 6.1's wrong counts at 99 units again |

- **Point 6, a second problem on 9030 alone (A and B).** Every other brain grows only its first problem, which has no trial. A later problem in the same home takes the riskiest new path: eleven batches in one trial, eleven tickets, one undo, the never-forget check read once. So after its look the learned 9030 poses its second try's problem. It must pass at exactly 99 new units with all 96 held-out right; the new units equal the drawn ones for that problem; the first problem answers all its texts as before with unchanged weights; no ticket is left over. If this problem alone takes more than 3 core-hours, counted from each start of the program, it is stopped. The first problem's answers are saved before the second one's first start, and a restart compares with those (D). If only point 6 fails, points 1 to 5 still stand, and stage 1 waits.
- **All six, and at most one twin passes:** ready, the new stage 1 may be prepared. Anything else goes to A and B by name. A learned brain that fails by one text is a finding, not a reason to run it again (B).
- **Printed:** the second problem's seconds per attempt and memory with 198 units in the brain; exams, places heard, thinnest pair, held-out of every brain, and core-hours apart for growing and reading. They replace the rough cost in the plan.
- **Point 5 is weak by itself:** 6.1's counts at 99 are zero everywhere. Points 3 and 4 carry the check.
- **The tree:** one local merge of batch 12's final head 2fadbc289 with growth's head for (p) 14, once C and D have confirmed it. Growth's branch lacks PR 199, without which a lesson takes several times as long. No conflict. **The one that runs: a89c647af = 2fadbc289 + 387207656 (growth's head, confirmed by C and D), `src/` tree fa830cf78aec.** Started 2026-12-26 20:27Z with floor99.py 962622da (405035f7 with the GO line on). `quiet.v1` is in that head too and stays off. All eight run on one merge to the end, and all of `src/` is compared with main later. A difference holds the result, as in section 6.

**Result (2026-12-26 22:19Z): every line met, "ready: the new stage 1 may be prepared".** Exploratory, exposed seeds, the author's own reading. Eight brains, no restart, one clean commit a89c647af, floor99.py 962622da.

| | Learned 9000 | 9015 | 9030 | 9048 |
|---|---|---|---|---|
| 1. Passes at | 99 units | 99 | 99 | 99 |
| 2. Held-out wrong of 96 | 0 | 0 | 0 | 0 |
| 3. Units equal the drawn ones | yes | yes | yes | yes |
| 4. The copy answers as its owner | yes | yes | yes | yes |
| 5. 6.1's counts again | yes | yes | yes | yes |
| Units on the needed pair | 99 | 99 | 99 | 99 |
| Units on the thinnest word pair | 6 | 6 | 5 | 5 |
| Covered new problem | solved | solved | solved | solved |

- **All 16 attempts at 99 units were right on every exam text and every held-out one.** The four attempts before growth got 22 to 50 of 128 wrong.
- **Point 6, the second problem on 9030:** passed at 99 new units, 0 of 96 wrong, units equal the drawn ones (all 99 on the needed pair, thinnest 7). The first problem's answers and weights are unchanged, no ticket is left over.
- **Shuffled twins: 0 of 4 pass** at 99 units. 24 to 43 of 96 held-out wrong, no unit on the needed pair.
- **Cost: 4.9 core-hours in all.** A set takes 0.40 to 0.42 core-hours to grow; the copy check and one new problem 0.09 to 0.10 more. Memory peak 1.3 GB.
- **A second problem costs more:** an attempt takes 281 to 308 s before its units are there and 273 to 457 s after (all with the first problem's 99 in the brain), against about 185 s for the first problem. The eight took 0.76 core-hours. Memory peak 2.3 GB with 198 units.
- **What it does not show:** nothing on a new seed. 99 was chosen on these four seeds, and point 5 repeats a result already seen.

**Compared with what will be main (22:20Z, before landing).** Merging batch 13's head 4d430cd44 (which holds batch 12) into a89c647af has no conflict and changes two files under `src/`: `instruments/g6_posed_binding.py` and `instruments/sleep_pruner_census.py`. Both belong to G6. The first is never loaded in such a run (checked in a whole fixture run); the second is loaded only because `sleep_pressure.py` takes `N_SEEDS` and `admit_seed` from it, and both are unchanged. So the brains ran on batch 13 plus growth's PR 209, as far as these heads stay the ones that land. PR 209 is not in batch 13, so main itself has this code only a batch later.

## 7. Owed before a new stage 1 or the exam
**A planted run on three places (B).** An uncovered problem has 24 word triples, not 12 pairs. 72 units give 6 for each pair; the same for each triple is 144 units, above the budget of 135. So an uncovered problem may fail to grow even when every unit hears the right places. How many units it needs is measured first, as in the plan's 10.4.

**Result (2026-12-26 09:02Z): no size meets the check. By the lines agreed before the run, the question goes back to A and B.** Exploratory. Seeds 9000, 9015, 9030 and 9048, one uncovered problem each, sets of units that all hear the three right words. Judged by growth's rule: 3 of 4 attempts pass the 128 exam texts, the fourth among them, and the fourth has all 96 held-out texts right.

| Units | Seeds that pass | ... with all 96 right | Attempts passed | Mean wrong of 128 / of 96 |
|---|---|---|---|---|
| 72 | 0 of 4 | 0 | 0 of 16 | 9.75 / 5.94 |
| 108 | 0 | 0 | 0 of 16 | 4.56 / 3.31 |
| 135 | 0 | 0 | 1 of 16 | 2.12 / 1.19 |
| 180 | 1 | 0 | 6 of 16 | 0.81 / 0.81 |
| 216 | 0 | 0 | 7 of 16 | 0.62 / 0.56 |

- **Today's budget of 135 is not enough for an uncovered problem here,** even with every unit on the right words.
- **More units help up to 180, and little after that.** The step from 180 to 216 is too small to tell from chance with 16 attempts.
- **From 180 units on, thin triples are not where it fails:** 0 of 184 answers wrong on triples with three or four units at 180, 0 of 124 on four or five at 216. At 180, all 13 wrong answers are on six texts; three of the six make 10 of the 13, wrong on 3 or 4 of the 4 attempts of their seed. So mostly the same few texts fail again and again.
- **Not known: why.** Each triple has only 5 or 6 taught texts, about half of what a word pair has. Too few taught texts, or too few lessons, are both possible. Neither was tested.
- With a fifth attempt (printed, not judged) one seed meets the check at 216, still no size.
- **Limits:** the kindest case, since a brain that grows has some units on other words. Texts and splits were already used in the look, so nothing is claimed about uncovered problems.
- **What it does not touch:** the test in section 6. Its first problem needs two places, where 72 useful units were enough.
- Program `triple.py` dd273473 (read by D as 5767dcfa, then GO only), with `stage1.py` 3e9c3dc1 and, for the control, `planted.py` a075652c, on main 549f93111. The control repeated. 1.5 core-hours. Files in the shared folder `g10/grown-set-practice-1224/stage1/triple`.

**The next look, lines fixed by A and B before it runs (2026-12-26 09:04Z): why do the last texts fail?** Exploratory, nothing grows, stop above 4 core-hours. Same four seeds, problems and splits, 180 planted units, four attempts each, judged as above. D reads `why.py` first.

**The form was changed at 09:47Z, before any of the four seeds ran.** Reviewer D saw on practice seed 9900 that the reader changes no weight once every taught text leads by its fixed margin: after 5 to 8 of 25 epochs. More epochs would repeat the same reading, so the arms with 50 and 100 epochs are gone and a wider margin comes in.

| Arm, a new reader for each attempt | Epochs |
|---|---|
| as it was: 32 groups. It must repeat the logged attempts, or nothing is concluded | 25 |
| 64 groups. The 32 more are in no part of the new problem | until a whole epoch changes no weight, 100 at most |
| wide margin: 32 groups, a taught text counts as learned only at twice the margin | the same |

An arm **fixes it** when 3 of 4 seeds pass with all 96 right. Fewer wrong answers without that is "neither"; the totals are printed.

| Result | Then |
|---|---|
| learning had stopped before epoch 25 on all 16 attempts as it was | "too few lessons is ruled out"; else the number of attempts goes to A and B |
| only 64 groups fixes it | too few taught texts: the family's taught share goes to A and B |
| only the wide margin | the reader stops too early: its margin goes to A and B, with growth's thread |
| both | a wider margin is enough, the taught share is not raised |
| neither | the wrong answers are counted by cause, below |
| the wider margin, by the engine's own test, is reached by 95% of the last epoch's lessons on fewer than 12 of 16 attempts | nothing learned about the margin: to A and B |
| an arm had not finished at 100 epochs | if it fails, that rules nothing out |

- **Causes (B):** a wrong answer is held against the right texts on its own triple in the same attempt. "Direct": with their direct part it would be right, and with their units part still wrong. "Units", a weak push from the units: the other way round. "Mixed": neither. "Alone": no right text on that triple. More than half of all wrong answers decides; each count comes with its number of different texts, and for each arm apart.
- **"Direct" and "units":** the lead is the right label's drive less its strongest rival's. "Direct" is that lead with every unit silenced, "units" is the rest.
- **Why twice:** the first guess was four times. On practice seed 9900, only whether it can be reached was looked at: at four times 26% of the lessons in the last of 100 epochs were right by it and learning had not finished, with 412 of the reader's 2,304 weights at their limit. At twice, all 128 taught texts after 13 epochs, with 31. (A first count of "115 of 128 at four times" used a lower bar than the engine's and was wrong; reviewer D found it.) A and B agreed at 10:03Z. The program also printed exam counts for 9900. They were not opened; if anyone opens them later, that is written down here with the date.
- **If the wide margin does not fix it,** the result says "twice the margin does not help", not "the margin is not the cause". Wider ones run into the weight limit for some texts, so a wider test needs another limit too: a question for A, B and growth's thread.
- **Limits:** both arms show a cause, not a setting that could be used. In a real home the 32 more groups belong to earlier problems (B).
- "ace ape bag beg cue" fails on seeds 9015 and 9030. Both of those problems use the same third place, so it is one labelling with two different taught halves, not two unrelated problems.
- **For the exam's amendment (B):** until this is settled, anything in the exam that needs an uncovered problem solved after growth can't be met at 135 units.

**Result of the look (2026-12-26 11:50Z): neither arm fixes it, and the cause is not named. By the lines above, nothing more runs until A and B answer.** `why.py` f68ab498 (read by D as 45f139df, then GO only), main 549f93111, 1.4 core-hours. The reading as it was repeated all 16 logged attempts.

| Arm | Seeds that pass | ... with all 96 right | Attempts passed | Mean wrong of 128 / of 96 | Last epoch that changed a weight |
|---|---|---|---|---|---|
| as it was | 1 of 4 | 0 | 6 of 16 | 0.81 / 0.81 | 5 to 11 |
| 64 groups | 1 | 1 | 5 of 16 | 0.69 / 0.12 | 4 to 14 |
| twice the margin | 1 | 0 | 4 of 16 | 0.94 / 0.69 | 8 to 17 |

- **Too few lessons is ruled out:** learning had stopped before the last epoch on every attempt, and every taught text was right.
- **Twice the margin does not help.** It was reached on every attempt. That says nothing about wider ones.
- **64 groups does not fix it.** Held-out answers were wrong 2 times in all instead of 13, exam answers 11 times instead of 13. Held-out was not the bar, and four seeds are few.
- **Causes, both arms, 39 wrong answers:** direct 7, on 4 texts (2 + 5 by arm); units 0; mixed 32, on 7 texts (11 + 21); alone 0.
- **The same few texts:** "ace ape bag beg cue" on seeds 9015 and 9030 and "act add ark bit dig" on 9048 make 10 of the 26 wrong answers as it was, 10 of 13 with 64 groups and 12 of 26 at twice the margin. On them the units push less than on the other texts of their triple, and the direct lines push the wrong way or less than usual.
- **Looked at afterwards, not in the lines (features only, no reader taught, no answer read):** on all 864 texts of each of the four problems exactly the expected units fire. So a missing unit is not the cause. On "ace ape bag beg cue" of 9030 the units light 20 new lines of the 256, fewer than on any other text of its triple (22 to 31); on "act add axe bow den" of 9000 they light 6, near the least of all texts. On 9015 and 9048 the number is ordinary.
- **A guess, not shown:** units and words write on the same 256 lines. Where a word already lights a line, a unit that also drives it changes nothing the reader can see.

**A and B on this result (2026-12-26 11:56Z, both recounted the four files): nothing more runs now, the reader's margin stays, stage 1's next plan goes on with covered problems.** Before anything is built for uncovered problems, a check on features only, with its prediction written first and on practice seeds other than these four:

1. B: within a triple and an attempt, texts on which the units light fewer new lines have a smaller units part. If that does not hold on at least 3 of 4 seeds, the idea of shared lines is dropped.
2. A: for each text, how many of its lit lines are also lit by taught texts with the other answer. The texts this calls hard are listed before the wrong answers are looked at.
3. B: beside it, how many taught texts lie close to the wrong one.
4. A: what a line of its own for each unit costs (reader size, time per lesson at 135 and 1,000 units), beside the same number of extra shared lines.

Too few new lines alone cannot be the answer: the two texts with a low count make 10 of the 39 wrong answers, the two with an ordinary count 16.

## 8. Rulings
| Question | A | B |
|---|---|---|
| "every set" is the brain's own search, because it reads only taught texts and labels | yes | yes |
| the shuffled twin stops at its partner's number of units | yes | yes |
| limit 1: name it and go on | yes, with an owed row and an owner | yes |

**A's signature covers the text and the build, off by default. The run starts only after C and D have read the code.**
**B's signature, once these edits are in, covers this test only:** four exposed seeds, 135 units, 64 attempts, C and D on the code first, stop and ask before 80 core-hours.
