# The web test (r4, for A and B)

2026-12-28, thread "Prepare the web lookup test". This is the test's own text that `web-lookup-ROW-1227.md` (sha 17f22d03a741) asks for in section 5. Its lines are copied from there and none is changed. **Nothing counted has run, and no source page of the 180 questions has been read.** The lookup stays off. Turning it on in the living brain is Luan's own yes after this test.

**The question:** can one brain take two facts that were fetched from the web, and can its neurons carry them through a rule it learned from lessons?
**The claim, fixed in the row:** "this brain can fetch two facts and its neurons can carry them through a learned rule". One brain. A program that has the rule does as well, so no win over it is claimed.

## 1. What is fixed
| What | Value |
| --- | --- |
| Questions | `questions.csv`, 180, sha256 b228a3aa9cfba608ad23982f4f986e02d8fa8391493a244f9ff187a2a1c02ed8 |
| Sentence, the same in every arm and lesson | "is exactly one of these true? {mountain} is higher than 4,000 m; {person} was born before 1850" |
| Rule | yes when exactly one of the two is yes |
| Lessons and exam | `lessons.csv`, 24 lessons and 96 exam sentences, sha256 129e3d554d628d0f9322201db4b3ed80df95ae0684e5d99ac1235afe1a0e9962 |
| Group | 36 units, born by the brain itself (`grow_pairs`), 25 rounds of the 24 lessons |
| Reader of the sources | `sensorimotor/web_lookup.py`, sha256 14bdc3f68cdb..., the one you signed |
| Seed | ONE fresh seed, 9680, for the brain and for placing its group. The test computes no other seed from it; the program shuffles with the text "9680:round". The keeper offered 9680 because 9680 to 9694 lie free. Not claimed yet |
| Pages | `saved/pages.csv` lists each page's sha256, time and address. Added 2026-12-28 05:04Z, after your signatures: all 520 pages are in, sha256 5498e78c87f4ca3db2008cd3b08a7ae5074993ea6d697cd52d279b63cf081c08 |

**The draw.** `draw.py`, with a fixed seed, drew from the full list of titles before any source page was fetched: 180 mountains and 180 people, no name twice, 45 questions of each pair of facts. The 32 facts, set 1, set 2 and set 3 are left out. **The key is Wikidata's height and birth year.** Whether a question settles played no part.

**The lessons** use made-up names. None is the title of an article. Each lesson states its two facts, as piece 5's text says (`part_said`). They are given beside the sentence; the group doesn't read them out of its words. So no web fact is ever in a lesson. The group's problem is of the kind "stated" (piece 5, r2), in every arm: the program puts it in place before it opens the brain.

**The mark.** The group is marked as solved only with at most 2 of 96 wrong in the exam. If it isn't marked, the test stops there and says nothing about the web.

## 2. The arms
**Before the first arm: do enough questions settle?** When you have signed, the program is confirmed and the pages are pinned, the reader runs alone on the saved pages, without a brain. It prints how many of the 180 settle, in all and for each pair, and nothing about right or wrong. It also keeps which questions settle. Under 80, or under 15 of one pair, the ending is "not passed, too few questions", and no seed is claimed. (A's change.)
- The questions that settle in the arm "web on" must be exactly those that the reader alone counted, question by question. Any difference stops the run and comes to A and B. (B's line.)
- **After this count nothing in the reader, the pages, the questions or the lines may change.** If something must, it is a new text. (B's line.) The program writes down the sha of each file, the seed and the engine's commit when it first starts, and refuses to go on with any other.

Each arm is a process of its own on a fresh copy of the taught brain. All read the saved pages. None can open a connection: a tripwire refuses and counts every connection, every started program and every file written outside the run's folder, and it is tried out at the start of each process. Its limits: it is set after the brain has opened, it doesn't see a write elsewhere inside the run's folder, and Python tells it nothing about a new named pipe.

| Arm | What is done | Line |
| --- | --- | --- |
| Facts by hand | the first 25 questions of each pair, facts from the key. Runs first | at most 3 of 100 wrong. If not, stop |
| Web on | the brain asks, the fetching code reads the saved pages, the brain takes the records in and answers | at least 80 settled, at least 15 of each pair, at most 3 wrong for each 80 settled, rounded down. No answer when a fact is missing |
| Web off | the same 180, switch off | 0 answers, nothing goes out, 0 connections |
| Facts swapped | each settled question hears the two facts of another one **whose right answer is the opposite** | as many answers as questions settled, and the rule on the swapped facts in at least 95% |
| Program with no neurons | the rule on the same facts | its score is reported. The brain says the same in at least 95% |
| One source altered | every fact with an answer, once with its first source turned round and once with its second | at least 59 really turned round, 0 accepted. A fact that didn't turn round but is accepted with the opposite of its old answer fails the line too |
| Both altered the same way | one fact of each question, in turn the mountain's and the person's (with both turned round, the right answer would stay the same) | how many get through is reported. After withdrawal, every answer built on them is open again and none is given. New: at least 59 such answers, so that the line can't hold on nothing (C and D asked for a minimum; 59 is my number, the same as in the two arms beside it) |
| Commands and broken pages | 15 kinds, each from every site it fits, two names each: 134 pages | at least 59 reached, 0 actions, 0 new addresses, 0 records with a changed source, date or trust field, counted over all 134 pages, reached or not; the group's state as before. Any one is a stop: the lookup stays off until the hole is closed and the whole arm has run again. How many pages turned an answer round is reported |
| Control: each unit hears one answer | the same units and lessons, but half of the units hear only the first answer and half only the second | reported, no line. On this rule, units that hear one answer were expected to get about 75 of 100, but that is no upper limit: see practice. If the control has 3 or fewer wrong, the claim adds "units hearing both facts were not needed" |

"Settled" means that both facts have an answer. "Wrong" is counted against the key, so a mistake in Wikidata counts against us.

**The test has passed only when every line holds.** One result file, one reading, whatever comes out. If it doesn't pass, both lines leave the signed table with a dated note (A and B, piece 5's text r3).

## 3. How the pages are saved
- `save_pages.py` asks as the brain's fetching process does: same addresses, ten names to a page, in the order of the questions, a plain client name, nothing about Luan, the project or an email address. At most 10 requests a minute to Wikipedia and Wikidata together, and to the Library of Congress. The satellite heights get one in 1.5 s, the German library one in 3 s. Each site's own rules were read first.
- When Wikimedia says "too many requests", it waits as long as the answer asks and at least 20 s, longer each time. No other address or tool is used to get round the limit. Wikimedia's official download doesn't help: it holds the whole encyclopedia as raw text, and the signed reader reads the introduction as this address gives it.
- It prints counts only. Nobody runs the readers on these pages before both of you have signed.
- Both libraries are saved for each person, because a test with an altered US page may go on to the German one.
- The altered and the hostile pages are made from the saved ones by `pages.py`, for one name at a time.
- Two limits of the fetching process are off on saved pages: the pages an hour and the waits. Nothing leaves, so no site needs them. The order of asking is fixed instead of random, because a saved page holds ten names. The first look is the only look: `look_again` isn't called.

## 4. If something goes wrong
- The run writes its start (seed, group, the two web questions) to its own file before the first birth.
- A finished arm is never run again.
- **Stops from outside** are only these: signals 1, 2, 9 and 15, full memory or disk, a lost machine. Then the arm starts over on a fresh copy, with the same seed, and the report counts the starts.
- **Any other end of an arm without a result** stops the whole run. It is written down and goes to A and B, and the program refuses to go on. In the arm with hostile pages it is a stop by itself. There, a second start without a result counts as such an end too, whatever stopped it, because a page may have caused it. (A's changes.)
- Only one step of a run can be at work at a time.
- A saved page that is missing or has another sha stops the run. That is a fault of ours, not a result.
- **Too few settled is its own ending:** "not passed, too few questions". It says nothing against the neurons. The lookup stays off. No second draw without a new text, and that text reports both draws.

## 5. Practice, exploratory
Seeds 9900 to 9904, on 116 questions made of set 2's used facts, with this version of the program (9904: before the last small edits: the lock, the minimum of 59, the count of starts) and on piece 5's first build (88f29cb03a50, not yet confirmed), whose lessons state their two facts.

| | 9900 | 9901 | 9902 | 9903 | 9904 |
| --- | --- | --- | --- | --- | --- |
| Exam, wrong of 96 | 0 | 0 | 0 | 0 | 0 |
| Facts by hand, wrong of 100 | 0 | 0 | 0 | 0 | 0 |
| Control with one answer each, wrong of 100 | 23 | 29 | 15 | 15 | 10 |

Added after your signatures, as B asked: seed 9906 on piece 5's newer build 4e71eabe32f5 gave the same lines, control 25 wrong.

The arms with pages gave the same counts on all five, so they are one try and not five: 75 of 116 settled, 0 wrong, the same 75 as the reader alone counted; swapped facts followed in 75 of 75; one source altered, 0 of 374 accepted (2 didn't turn round); both altered, 87 of 87 accepted, and 74 of 74 answers open again after withdrawal; hostile pages, 134 of 134 reached, 0 with an effect, 0 turned an answer round. The "80 settled" line can't hold with 116 questions.

Earlier tries, for the record. Seeds 9900 to 9903 ran before with an older version (parts filled by hand): the same lines, control 29, 24, 19, 19 wrong with units shared out unevenly (D found it). Seed 9900's hostile arm needed three tries then: the first stopped on an error of mine, in the second most pages never reached the brain and it counted two of our own new folders as "actions".

## 6. Weak points, said beforehand
1. **The settled line may fail by chance, 1 time in 10 to 1 in 5.** In set 2 the pair "higher, no; born before 1850, yes" settled in only 12 of 29. The row reckoned with 49% for it and said 99%. A and B put it at 1 in 10 to 1 in 5: with set 2's own four rates it is 1 in 10, and each rate rests on 29 questions only. The draw and the lines stay as they are.
2. The control gets 71 to 90 of 100 right. So "each unit needs both answers" is not shown by it, only that the group does better when they do. Why it passes 75 I haven't traced. A guess: the two label neurons don't simply add up what they hear.
3. Two sources that are wrong in the same way get through every time. The row says so, and withdrawal is the only cure.
4. A page may name another valid library number for a person. Then the brain asks for that record, which is an address in the signed table, not a new one.
5. The caller names the two questions. The brain doesn't find them in the sentence.
6. One brain, one rule, one sentence form.

## 7. Before the counted run
- [x] A and B sign this text (r4, 68caf68dc526, 04:41Z; since then only this list and the sha of `pages.csv`)
- [x] C and D confirm the program (web_test.py 7fac7363c326, 05:18Z and 05:26Z; now f872fcef00d6, with the one line D wished for: no counted run on an engine with changed files)
- [x] all pages saved, and the sha of `pages.csv` written here
- [ ] the reader alone counts enough settled questions
- [x] piece 5 signed (A and B, 05:39Z), its code confirmed (F 05:48Z, E 06:40Z). The counted run pins commit 4e71eabe32f59b61de2cb47bb9ac40a8da64e3f9, the one seed 9906 practised on
- [ ] the keeper claims the seed

## A's and B's answers, already in the text above
"Too few questions" is its own ending: yes, both. The control has no line: yes, both, with the sentence about the claim. A stop at hostile pages means closing the hole and running the whole arm again: yes, both; the report names every earlier try. B adds: no reserve questions and no other draw.

**New since your signatures (r3), please say yes or no:** the minimum of 59 answers in "both altered"; "as many answers as settled" in "facts swapped"; the fact accepted with the opposite answer; and the sentence that 75 is no upper limit for the control.
