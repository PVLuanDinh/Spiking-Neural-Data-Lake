# A real model as SNDL's ears: the program that calls it (r6)

Dec 29, 2026. Goes with the signed design `ears-mouth-DESIGN-1228.md` (r3), which left out how a model is called. **Nothing has been run.** A run needs Luan's yes, and Luan is asked only after the contest's practice, which comes first on the free graphics-card hours. r2 takes in A's six points on r1 (A1 to A6), r3 B's four (B1 to B4), r4 reviewer E's four on the program (E1 to E4) and how the exam's sentences are being written, r5 B's two on that (B5, B6), E's word for the prompt (E5) and A's note on the checker (A7), r6 the sentences as they were written.

## 1. What it does

`tests/ears_run.py` gives the harness its one missing function, `ask(prompt)`, and runs test 1 (made-up rules, known facts) and test 3 (hearing). Test 2 isn't in it: it waits for the contest's round 1.

| Choice | Value | Why |
|---|---|---|
| Model | the contest's Gemma 4 12B, same file (checked by its sha256) | already chosen, already on the way; its result and the contest's can be compared |
| Way of calling | the contest's own `Model.ask`, unchanged | read by C and D; it stops the run if a prompt doesn't arrive whole, and keeps every reply in a file |
| Each call | one message, no history | B1 of the design |
| Settings | temperature 0, no thinking, at most 400 tokens a reply | the ears copy words and don't have to reason |
| A reply that was cut | says nothing | half a form must not count |
| A form with a fault | "please say it another way" | the design's own rule; the model is not forced into the form by the server, so its faults show |

A prompt that comes twice is asked once. At temperature 0 this saves time and changes nothing.

**Size (estimate, not measured):** the exam is about 1,000 different calls with short prompts, the practice with all wordings at most about 2,600. At the contest's measured 27 tokens a second on a free T4 card, both together probably take two to three hours, plus the starts. Luan is told the whole, not the exam alone (B4).

## 2. What I found while writing it

1. **Test 1 on made-up rules holds only two mouth calls.** The mouth gets the question's name and one of two answers, never the sentence. So at temperature 0 its 400 sentences are two different prompts. That half still checks the wiring, but its "196 of 200" is no measure of the model, and the report says "the wiring only" beside it, with the number of different prompts. Its count is never quoted alone. The known facts are 400 different prompts, so the verdict on the mouth rests on them.
2. **A misheard sentence can land on the other card.** The program would have stopped there, because that card had no right answers. Every line the ears can make now has one, and a file without them is refused.
3. **That half also held a hidden bar for the ears (found by B, B1).** A sentence the ears asked back about counted as not followed: with 192 exact lines and 8 questions back, test 3 passed and test 1 came out UNCLEAR. Now only the sentences that got an answer from SNDL in both runs are judged, at least 190, with at most 4 a run where the mouth says something else. "At most 2 say the right answer" stays. It changes the signed table; A and B agreed on Dec 29, before any model was run.
4. **A question counted as a statement** (E's note on r3): "Is it so that it goes out today?" is now refused.

## 3. The exam's sentences

- **Another thread's Claude writes them,** one that hasn't seen the patterns, from the card and the wanted lines: 200 sentences, 100 with a gap, 100 traps, and 200 new known facts (A3). They decide.
- **A second reader checks them** (A1): it sees the card and the sentences, not the wanted lines, and says what it hears. Where the two differ, the sentence is replaced before the freeze. The number replaced is printed beside the result: the checker is a Claude too, so this also takes out sentences that are hard for a model, and the result speaks about clear messages (A7).
- **At least 20 sentences by Luan or another person** stand beside them, reported apart, with at least 5 traps and 3 with a gap (A2). If one becomes a wrong line, nothing is joined until A and B have looked at it. They show little: with no wrong line in 20, the true rate can still be up to about 14%.
- **A file with a fault is refused before the first call (B2):** a wanted line that no card gives, not 20 traps of each kind, a wanted line for a trap that may give none (only a correction has one, E1), other cards or right answers than the practice, or a sentence or fact that also stands in the practice file, whatever its capitals, stops or order (E2).
- **Harder than the practice, my choice:** weight and way of travel may also be said in other plain words ("goes by plane") in about a third of the messages. People do so too. So that the wording isn't chosen on an easier task, half of the 200 practice sentences do it as well (B6); this thread wrote them without a look at the exam. And the ears' prompt now says that other plain words for a listed value count; before, a model that obeyed would have said "not said" (E5).
- People's sentences go into the same file under `people` and have a test of their own, without a verdict.
- The writer sees the card, the wanted lines and the kinds of gaps and traps, and nothing else.
- This changes the signed design: people's own sentences are owed before the exam, not before the practice.

**Written on Dec 29,** by one fresh thread and checked by another. Neither had seen this work. Round 1: 4 of 500 messages and facts were read differently and written anew; round 2: 0 of 4. This thread knows only counts. Of the 200 complete messages, 108 say the way of travel (94), the weight (24) or both (10) in other words. That is more than the third that was asked for, so the practice was raised from a third to half. The exam file passes the program's check against the practice file.

| File | sha256 |
|---|---|
| exam.json | 1d59339d2f4e988243573fc2849697f5b99949cb9e975682da6215de7c016919 |
| messages.jsonl | 369b524536fcf7638f30b36feeeef873de74111672b9e622db0f36998f06b6f8 |
| facts.jsonl | 98b3d4b30521c1b3f7d22a714c8ea3bd9232f256833c356106f2e097eaa8d7af |

People's 20 sentences are still owed. They go into the file before the exam, which gives it a new sha256.

## 4. The order of a run

1. **Practice** on the sentences of the tests (`ears_run.py write FILE`), test 3 first. At most three wordings of the ears' prompt and three of the mouth's may be tried, and all tries are reported. Best for the ears: the most exact lines among those with at most 2 wrong lines of each kind. Best for the mouth: the facts. A tie keeps the first (B4). If none meets the lines, the exam stays shut and its sentences unspent (A6).
2. **Freeze** the wording that did best, by the sha256 of the harness, before anybody who can change the wording opens the exam's sentences.
3. **The ears without a model** (`no-model`): the first card word found, on the exam's sentences, by the same lines (A5). If that passes too, such cards need no model as ears. But it can only find the card's own words, so the messages in other words make it miss 190 by our own choice. So the exact lines, with and without the model, are printed in two groups: messages with all five values in the card's own words, and the others (B5). If the word search is as good on the first group, the report says so (A). "A model is needed" may be said only with both figures beside it. The mark of 190 of 200 stands over all.
4. **Exam, once,** by the lines of the signed design, test 3 first. If it fails, test 1 needn't run: the fixed sentence already is the mouth. A miss is reported as a miss; these sentences are then spent.
5. **Does the model know the facts?** (A4) Each is also asked once without SNDL's answer. Under 190 of 200 right, a pass on the facts becomes NO VERDICT (a fail stays a fail), because a mouth that doesn't know better can't be seen correcting.

**Lost replies (E4):** ears that say nothing on every gap and trap make no wrong line, so they pass those two parts. That stands, because the person is asked again. The report prints for each part how many replies were empty or no form, and how many were lost in all.

**No result is ever written over (E3).** A run that was cut short goes on where it stopped; a finished one needs a new folder.

Every report holds the sha256 of the model, the sentences, the harness, `ears_run.py` and `contest.py`, taken before the first call. The contest's call keeps every reply in `calls.jsonl`, and a few are read by eye (F's note).

**What a pass says (B3):** "sentences written by another model, about this one card". It allows joining in throwaway homes. Before the living brain uses the ears, Luan's own messages are counted by a line that is signed first.

**A limit:** all wordings and the exam use the same card, so a pass holds for that card. Each new card gets its own small hearing check before anybody uses it (A).

## 5. Not covered

- The few lines that start it on Kaggle. The contest's `kaggle_run.py` has never run yet; I'd write them once it has.
- Joining anything to SNDL. Nothing in `src/` changes, and PR 222 stays a draft.
- Review by 2027-02-28, with the design: used or deleted.
