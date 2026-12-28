# Correcting the rule of a group whose parts are recipes

2026-12-28, thread "Let Luan correct a rule the brain learned", for reviewers A and B. Third slice of `DESIGN-1228-r2.md`
(d1bc0d538d20), after `GROUPS-1228.md` (web groups). It lifts the refusal `RULE_RECIPES` that you asked for there. Off in
the same way (`CORRECT_LIVE`, 2027-02-28). Built on landing batch 22. **r2: with the changes of A and B (17:31Z, 17:32Z), marked with
their letter.**

## 1. What Luan says

The group hears the answers of two solved problems and has learned what each pair means. He names one pair, in the
parts' order, and the new answer: `correct <group>: every GOAL GREET = GOAL`. Chat, command, undo, the journal row and the
four conditions of r2 stay as they are.

## 2. What is new

**2.1 The parts are asked about the group's own text.** For a web group the lesson states the two facts. Here each part reads
the text that the group is asked about, as `held_items` does and as its lessons did. That decides which saved texts are in
the case. What the parts said on each saved text stands in the row, so a replay asks no part.

It is not the pairing of the solved mark, which gives the parts texts of their own (question i with text i). With that
pairing a sentence would be taught the new answer because of what its parts say about other sentences.

(B) If a part now says something else about a saved text than when the group was solved, the correction is refused
(`RULE_PARTS_MOVED`). To know that, the solved mark of such a group now also keeps what its parts said about each of its own
texts (`said`). A group marked before this has no such list and is refused by its own name (`RULE_MARK_OLD`); there are none
outside tests. `said` in a solve row is a one-way door: an older build refuses to read such a row (F).

**2.2 The new questions.** Two kinds. **(B) Each kind meets the four conditions by itself:** all in the case follow, at most 10% of
the others change, at least 3 in the case and 10 outside it.

1. every never-taught text of the group (validation and future), with what its parts really say about it;
2. the questions of the solved mark: each saved text with the pair the mark gave it, where that is another pair.

I leave out "each saved text with all three other pairs", which web groups use. Here a text always gets the same pair, because
its parts are fixed, so most of those questions can never come up. Kind 2 is in because every later check asks it, and
because only there does a text stand with a strange pair: it alone shows that the rule hangs on the pair and not on the words
(B). The practice reads the three other pairs once and prints how many follow, never as a limit (A).

**2.3 The later checks.** The mark stays as written. A corrected answer is put on it by question and never by text: the mark asks
a corrected text mostly with another pair, and there its old answer is still right (A). The row keeps two lists (B):

- `fixed`: the mark's questions in this case. Their answer is the new one.
- `harmed`: its questions outside the case that answer otherwise than the mark, or than an earlier correction made right,
  each with the right and the present answer. The list is always the whole one, over all corrections of this group, and
  may hold at most 10% of the mark's questions outside the case. Otherwise the correction is held.

(E, F) A group that does not meet its mark before the correction is refused (`RULE_MOVED`). So an answer lost for another reason
never passes as harmed by a correction.

The checks at a retirement, a trial and a birth hold the group to the mark with both lists on top, so nothing is blocked.
Luan's answer line gives the number of harmed questions if it isn't 0. An undo puts both lists back as they were.

**2.4 Refused by name.** A part that is not in the brain or not solved (`RULE_PARTS`), and one that moved (2.1). A part itself stays refused, as before
(`CORRECT_PART`): its answers are what the group was taught on.

## 3. What it costs

A gs. group has 128 saved and 224 never-taught texts, so there are more reads than for a web group (4 to 18 seconds). The
time at full size is not measured; the practice does that. Marking such a group solved now
also costs two part reads for each saved text (`said`), under the brain's lock (E). Chat reads the saved texts too before it answers, now
under the same lock (F). Both count for
point 2 of section 6 of r2 (a worker or a limit, so that an E-STOP never waits), owed before live use.

## 4. Tests and practice

`tests/test_recipe_group_correction.py`: one row changes, taught and never-taught texts, and the others stay; `held_items` and
the retirement check pass after it; a corrected text that the mark asks with another pair keeps the mark's answer; a
planted change of an answer is refused; a harmed question lands in its list, and too many hold the correction; exact undo of
weights and lists; a restart; the refusals.

**Seen in the small test, never evidence** (40 saved texts, one row, 2 lessons): all 23 never-taught texts of the case followed and
none of 57 others changed, but 2 of the 18 strange questions outside the case did. Both ask a corrected text with another
pair, so there the new answer clings to the words, as B feared. At the limit of 10% the correction was held. The test then
raises the limit to 20% to go on. Whether a full group (128 saved texts) passes at 10% is what the practice has to show.

**Not shown yet: that it works on a brain at full size.** The practice (four used brains, all four rows, both kinds reported
apart) is owed before live use and before any sentence says so. It waits, because Luan said on 2026-12-28: no tests right now.
A small group can be refused for too few questions of its mark in a case (`RULE_UNSEEN`).
