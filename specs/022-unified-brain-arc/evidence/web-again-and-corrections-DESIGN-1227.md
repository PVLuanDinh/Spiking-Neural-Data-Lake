# Looking again later, and Luan's correction: DESIGN r2

Dec 27, 2026. r1 (sha 9307a412e81a) with the 19 terms of A and B (web-again-corrections-r1-JOINT-1227.md, sha 891a6f0aa4df). It builds the first two lines of section 5 ("Owed") of `two-answers-group-DESIGN-1227.md` (r3, signed, unchanged). Both follow from the signed web text, section 1: "If the web can't settle it, the problem is unsolved, goes on the practice list and is looked up again later. A correction that Luan gives unasked is still a lesson and wins over a web record." Switched off, scratch homes only. No counted run follows from this text.

**One term is not followed as written, please say yes or no: term 19, "old rows are still read".** The three changed row types have new names (`web-owner.v2`, `web-withdrawn.v2`, `web-answer.v2`; v2 has other fields). But rows with the old names exist nowhere: the lookup was never on, and the code that wrote them is on no branch on GitHub. So nothing reads the old names, and an old row would be skipped and counted. Web records and guesses keep their names and are read as before.

## 1. What was missing
- A problem that got no answer left no trace. Only an answer that was given and lost its ground was listed.
- A question that didn't settle was never asked again. One where nothing came back at all went out again at every call, with no wait.
- Luan could close a question and open it again, by a call in Python. What Luan knows to be true couldn't be used as the answer.

## 2. The practice list and looking again
1. **The list is worked out from the lake at every step.** A problem that gets no answer is written down once, as an ANSWER row that says "none yet". Its key is the problem, the sentence and both questions. Open are:
   - "none yet";
   - an answer whose web record was withdrawn;
   - an answer that heard a "yes" where a "no" stands now, or the reverse, or where nothing stands now;
   - an answer that rests on Luan's word, once that word is taken back, also if the web says the same;
   - an answer whose recipe isn't the group's held digest now.
2. **When a question goes out again.** The first time at once. Then after 1 day, 2, 4, 8, 16 and 32 days, and every 32 days from there, without an end. Count and time come from the guesses that the brain writes before each asking. The same wait holds when nothing came back. A guess dated in the future counts as due now.
3. **By itself** goes out again what didn't settle, and a settled question that one source of a later record denies. A later settled record with the first answer restores that one.
4. **Never by itself:** a question that has an answer; one whose record was withdrawn; one where two settled records say the opposite; one that Luan left alone. There a person decides.
5. **Two calls, two duties.** `work_out` asks only a question that has no guess row, no record and no word of Luan's yet. Only `look_again(brain)` asks a second time. It takes Luan's words, takes the inbox, works out every open problem again, and then sends what is due: the longest overdue first, and only while fewer than 20 questions wait, so later looks can't hold up first ones. A problem whose group is gone is skipped and stays on the list. The lake is read twice a step (once more when Luan left a word), not once a problem. Nothing calls it yet.
6. **What a later look means for the counts.** Later looks are the harder questions, and each look is one more chance that both sources are wrong together. So the web test's error rate doesn't hold for them. The number of the look stands on the answer, for each fact, and in `--show` (0: the record came without a guess, as in a test). The web test counts each question's first look by the guess rows, and `look_again` doesn't run before its end.

## 3. Luan's word
1. **Four things to say about a question:** "yes", "no", "leave it" (nothing answers it) and "look it up". The newest counts, by its own time. They replace `close_question` and `open_question`.
2. **"Yes" and "no" are the answer,** before any web record, older or newer. The new answer names Luan's row by its sha256.
3. **"Look it up"** goes out once, at the next step, whatever stands. The web record it has, if any, answers until then. It lifts "withdrawn" and "leave it", and takes back an earlier "yes" or "no". If it doesn't settle, the waits start again from 1 day. If the question was out already when Luan said it, it goes out once more after that answer.
4. **Where two settled records disagree, "look it up" can't help.** The command says so and shows both records. Nothing stands until the wrong one is withdrawn, or Luan says yes or no.
5. **The mark stays "untrusted-data",** also when both facts are Luan's. Each heard fact names who said it: "the web" or "the owner". It is a log, never a label and never a lesson. Only the two signed lines, and only a name that a record or the list of articles has, letter for letter.
6. **Counted apart.** An answer that rests on Luan's word is never counted as settled by the web. The web test's home holds no owner row and an empty owner folder.
7. **"Still a lesson", read as of Dec 27:** the brain has no recipe for these two lines, so there is nothing to teach now. Luan's word is kept whole, as an answer that wins and not as a lake fact, so it can be taught once a recipe for that line exists.
8. **A correction of the RULE has no way in today** (r1 said it had). A solved group refuses every teach (`G9_SOLVED_FROZEN`), and `work_out` takes only a solved one.

## 4. The command and its files
1. On the PC: `python -m snn_data_lake.sensorimotor.web_records` with `--says "K2" "higher than 4,000 m" yes`, `--withdraw <sha256, or its first letters>`, `--show`, and `--why` for a reason. It never asks anything, and it works with the lookup off.
2. **It never opens the lake.** It leaves one file for each word in `<home>/web/owner`, with its own time and id, and says that it waits for the brain. The brain checks the file and writes it as it is, so taking it twice changes nothing.
3. **A wrong clock:** a word dated in the future counts from the moment it is taken, else it would win for years.
4. **`look_again` leaves `<home>/web/stands.json`:** what stands, from whom, at which look, and what waits. `--show`, the check of a name and the check of a withdrawal read that file and the title list. So before the first step only names from the title list are known. If Windows refuses to replace the file because the command is reading it, the next step leaves it.
5. **Who can say it.** The inbox, the fetching process, the page reader and `web_think` never import the calls that write a word (T8). `look_again` only calls the taker. Whoever can write files under Luan's account could forge a word; the same person could write to the lake today.

## 5. Tests, written with it (tests/test_web_think.py)
- No answer: written once, on the list, worked out when its facts came. A group that is gone, or says nothing, stops nobody.
- The waits, day by day to the ninth look, also when nothing came back; a clock that was ahead; 2.3 and each case of 2.4; the order and the limit of 20; only `look_again` asks twice.
- A recipe that changed opens the answer. Luan's word beats a settled record, older and newer; taking it back opens the answer; "look it up" in each case, once and at once; two settled records and what the command says then.
- The words: newest by its own time, also when the older file comes last; taken twice; withdrawn and then looked up in one step; broken files; while the lake takes no writes; with the lookup off.
- The command with the lake's opening forbidden: right and wrong names, lines, words and sha256; what `--show` prints.
- The rest of the lake, all digests and the group's state are equal, as in the tests before. Off means nothing goes out, is taken in or is written.

## 6. Owed, with owner and date
| What | Owner | By |
|---|---|---|
| A way to correct the RULE of a solved group | the architecture thread | 2027-02-28, before the switch-on |
| Teach Luan's word once a recipe for that line exists | the architecture thread, with the row that builds such a recipe | dated line 2027-02-28 |
| Who calls `look_again` and how often; correcting from the chat, and so from the phone | the architecture thread | with the switch-on |

Not in it: a sentence that is understood, and more than the two signed lines.

## Signed
The text above, sha256 c3ac607a87d9, was signed by reviewer A and by reviewer B, each for themselves (2026-12-27, about 16:31Z). Both say yes to the way term 19 is handled. B's signature holds for a later sha if only the lines below or the code reviewers' fixes change.

## After signing (A's and B's points, no new signature needed)
- **Section 2, point 2.** After a guess that was dated in the future, the wait counts from the new asking: the last guess by its place in the lake, not by its date.
- **Section 4, point 3.** A word whose id is in the lake already isn't written again. So a word dated in the future keeps the first time it was taken, also when the brain stopped between writing the word and deleting its file.
- **Section 4, points 2 and 3 (reviewer D).** The brain also writes down when it took each word. A word dated later than the moment the next one was taken had a clock that was ahead, and then the next one is newer. Else a wrong "yes" from a clock 700 days ahead would beat every "no" for 700 days, or come back when the clock has caught up. The same holds between a withdrawal and "look it up". Two cases no rule can settle: the clock is put right while the old and the new word still wait for the same step, and a newer word that waits longer than the clock was ahead. Then the wrong word can win. `--show` shows what stands, and saying it once more after a step puts it right.
- **Section 4, point 4.** `--show` also prints when the brain left the list, and how many questions are due again but had no room. If 20 questions always wait, later looks never go out, and this number shows it.
- **On the switch-on list:** the live lake holds no row with one of the old names, and `read_web_records` skips 0.
- **The command (reviewer C).** One thing at a time: `--show`, `--says` and `--withdraw` exclude each other. What a page said is printed with its line breaks and terminal codes made visible, so it can't pass for a line of the list. "Look it up" says so when the name isn't in the title list and so can't go out. The number of questions without room leaves out those that wait already.
- **Section 2, point 1 (reviewer C).** Only a sentence that is text is taken. Anything else would be on the list for good and stop every later step.
