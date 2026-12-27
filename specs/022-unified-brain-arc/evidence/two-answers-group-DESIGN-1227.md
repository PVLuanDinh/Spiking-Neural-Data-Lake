# A group of neurons that hears two answers, and the web fact as one of them: DESIGN r3

Dec 27, 2026. r1 (sha f7cca53e3ad9) had a yes from A and B to all four questions, with ten terms. They are in here, marked T1 to T10. It builds items 9 and 10 of the signed web text (section 3) and the "missing today" line of the signed old-answers text (section 3). Neither signed file changes. r2 (sha 2f80048a18a7) was signed by both; r3 only adds the lines that they asked for with it, marked r3. Switched off, scratch homes only, exposed seeds only. No counted run follows from this text.

## 1. The practice try behind it (exploratory)
Programs and results: `code/two-answers-try/` (port2, port3, port4). Seeds 9900 to 9907, all exposed. **Units placed by hand, the two answers given by hand,** on the owner-drawn return port at the pinned offsets. Lessons: 24 texts, 25 rounds, today's reader rule (`label_margin_v1`). Wrong of 224 other texts:

| Arm, 36 units | 8 seeds |
| --- | --- |
| "Exactly one of the two" | 0 on all 8 (99 units: 0 on all 8) |
| "Both" | 0 on 7, 3 on one |
| "First yes, second no" (T5) | 0 on 7, 1 on one |
| "Exactly one", 48 lessons, answers swapped between texts in lessons and exam | 92 to 123 (guessing is 112) |
| Control (T2): units that hear ONE answer each, "exactly one", 48 lessons | 4 to 57 |
| Control (T2): the same, "both", 24 lessons | 0 on 6, 2 on one, 16 on one |
| Taught "exactly one", then asked 100 sentences with names and words that no lesson held | 0 on 6, 1 on 2 (of 100 each) |

**What it means, plainly (T2).** With all four pairs the group is a written-out table. Any rule over two answers is then easy, and the reader only learns which rows say yes. We chose the pairs; the brain didn't find them. The 224 texts are four cases in different words. The control shows that the reservoir alone mixes single answers a little, but not reliably. For "both", units that hear one answer each do nearly as well (0 wrong on 6 of 8 seeds). So part 2 of the old-answers test, whose rule is "both", can't show that the pairs are needed (r3). The number of units is fixed before any counted run.

It does not show: units born through the door, answers that come from real recipes and are sometimes wrong, or more than two answers.

## 2. What is built
**a. The group (`readout/posed_problem.py`).** A composite may carry `form: "pairs.v1"`. Without it every byte stays as today. With it:
- each unit hears exactly one answer of part 1 and one of part 2, and all four pairs of yes and no occur;
- it fires only when both arrive (threshold halfway between one arrival's peak and two's), hears no word, window 12, pinned offsets, no vote;
- the reader learns the rule from lessons by `label_margin_v1`. No unit credit. The connections never change;
- its reader code is `event.v1/raw`, always. **Why composites were refused it, and why that doesn't hold here (T10):** their own rules (unit credit, out vote, label_1a) read the rank code, and nobody had probed them on event features. This form has none of these. It learns by the one rule that is already used with this code on plain problems. The reader's list of users gets this line once PR 207's text is on main;
- so the living brain refuses it by the lock it already has for that code. One level only, as today;
- its pulse is the one of born neurons (`join_law_ordinal.v3`: a unit that fires delivers 1), and **the form itself says so.** With the older pulse it did not learn (14 to 27 wrong of 64). When I set the pulse by hand instead, a restart lost it: the group forgot its rule, and its held digest stayed the same. The eight nights test found that.

**b. The web read (new file `sensorimotor/web_think.py`).** `work_out(brain, problem, sentence, names)`:
- the group's own bound factory says which question feeds which part and which label means yes (`web: {lines, yes}`), so a caller can't mix them up. The answer names both (T5);
- it takes the standing web record of each question and gives the two answers to a SOLVED group by its held read, under the brain's lock (T1). Learning is off in it, it writes no journal row, and everything it touched is rolled back. **So no lesson, weight or label can hold a web fact;**
- it works the problem out anew at every call and never returns a stored answer. The ANSWER is a log (T6). An answer that can't be logged isn't given, because it could never be found again;
- no standing fact: no answer. A question never looked up goes to the inbox with the guess "don't know" (the brain has no recipe for these two lines). One that was looked up and didn't settle isn't asked again by itself;
- off unless the lookup's own switch is on.

**c. Which record answers (`web_records.standing`).** A settled record, but not (T4)
- when it was withdrawn;
- when another settled record says the opposite, until one of the two is withdrawn;
- when a later record has one source saying the opposite. A later "can't tell" changes nothing;
- when Luan closed the question (T7). That holds until Luan opens it, so a new lookup can't bring the fact back.

**d. The mark and taking back.** Three more schemas under the web tag: ANSWER (both questions, which part each fed, which label is yes, both records' sha256, the recipe's digest, `trust: untrusted-data`), WITHDRAWAL, and Luan's correction. `withdraw`, `close_question` and `open_question` are local calls by hand. The inbox and the fetching process don't import them (T8). An unknown sha256 is refused. Nothing is erased. Which answers are open again is worked out from the lake at every call: a named record was withdrawn, or its question now has no answer or another one. Working it out anew closes it. `read_web_records` neither returns these schemas nor counts them as skipped (T9).

**Not built here:** the sentence isn't understood; the caller names the recipe and the two things. A marked answer as an input to a further problem (nesting stays refused), the chat, a command for Luan's correction, units born through the door.

## 3. Tests, written with it
`tests/test_two_answers.py`: the three rules learned from 16 lessons, at most 1 of 64 wrong; answers of other texts, at least 16 wrong; 17 ways to break the form, each refused; each unit fires on its own pair and on nothing less; the living brain refuses it; it binds at the brain's own door.
`tests/test_web_think.py`: the four pairs of facts through "first yes, second no" (T5), with the group's state, all digests and the rest of the lake the same; each line of 2b, 2c and 2d. Eight nights and a restart, the group taught at the brain's own door: it still knows its rule, and every record but the web ones, and every held digest, equal to a brain that never thought with a web fact (T1).
Unchanged composites: today's composite tests.

## 4. Before the web test (its own later text)
- Units born through the admission door, their number fixed.
- One sentence form fixed before the draw, 180 different pairs of real titles, the same in all arms (T3).
- The control arm with one answer per unit (T2).

## 5. Owed (r3). Owner: the architecture thread
- **Looking again later.** The signed web text (section 1) puts a question that didn't settle on the practice list and asks it again. Here it isn't asked again by itself. Owed before the web test and before the lookup is turned on.
- **Luan's correction.** So far it only closes the question. Using what Luan said as the answer, and a command for it, are owed by the same time.
- **The units' pulse in the digest.** `held_digest` doesn't cover it, so a recipe can forget its rule while its digest stays the same. For this form the pulse can't differ any more; for other hand-placed units the gap is older than this text. Before any counted run uses hand-placed units across a restart, the digest covers the pulse or the run checks it directly. The seal of the signed old-answers text (section 6) must include it. Decided by 2027-02-28.
