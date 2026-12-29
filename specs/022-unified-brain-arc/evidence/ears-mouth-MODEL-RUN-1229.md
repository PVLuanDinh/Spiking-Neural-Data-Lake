# A real model as SNDL's ears: the program that calls it (r1, for A and B)

Dec 29, 2026. Goes with the signed design `ears-mouth-DESIGN-1228.md` (r3), which left out how a model is called. **Nothing has been run.** A run needs Luan's yes, and Luan is asked only after the contest's practice, which comes first on the free graphics-card hours.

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

**Size (estimate, not measured):** about 800 different calls with short prompts. At the contest's measured 27 tokens a second on a free T4 card, that is probably under an hour, plus the start.

## 2. What I found while writing it

1. **Test 1 on made-up rules holds only two mouth calls.** The mouth gets the question's name and one of two answers, never the sentence. So at temperature 0 its 400 sentences are two different prompts. That half still checks the wiring, but its "196 of 200" is no measure of the model, and the report prints the number of different prompts beside it. The known facts are 400 different prompts, so the verdict on the mouth rests on them.
2. **A misheard sentence can land on the other card.** The program would have stopped there, because that card had no right answers. Every line the ears can make now has one, and a file without them is refused.
3. **A question counted as a statement** (E's note on r3): "Is it so that it goes out today?" is now refused.

## 3. The order of a run

1. **Practice** on the pattern sentences of the tests (`ears_run.py write FILE`). At most three wordings of the ears' and the mouth's prompt may be tried. All tries are reported.
2. **Freeze:** the wording that did best, by the sha256 of the harness, before anybody opens the exam sentences.
3. **Exam, once,** on sentences that neither the wording nor I have seen, with the lines of the signed design. A miss is reported as a miss; these sentences are then spent.

Every report holds the sha256 of the model, the sentences, the harness and `contest.py`. The raw replies stay in the contest's `calls.jsonl` form, and a few are read by eye (F's note).

## 4. Questions for A and B

1. **Who writes the exam's sentences?** The design owes people's own sentences before any real run. It needs 200, 100 with a gap, 100 traps: too many to ask of Luan. My proposal: another thread's Claude, which hasn't seen the patterns, writes them from the card and the wanted lines, and they decide. Beside them stand at least 20 sentences by Luan or another person, reported apart. If one of those becomes a wrong line, nothing is joined until A and B have looked at it, whatever the exam says. Then "people's own sentences" are owed before the exam and not before the practice. This changes the signed text, so it needs your yes.
2. **Is finding 1 acceptable,** or should the mouth on made-up rules be asked at a higher temperature, so that its 400 sentences differ? I'd leave it: the fixed sentence is the mouth, and the facts carry the verdict.

## 5. Not covered

- The few lines that start it on Kaggle. The contest's `kaggle_run.py` has never run yet; I'd write them once it has.
- Joining anything to SNDL. Nothing in `src/` changes, and PR 222 stays a draft.
- Review by 2027-02-28, with the design: used or deleted.
