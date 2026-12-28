# Correcting the rule of a group that hears two answers, and who looks at web answers again

2026-12-28, thread "Let Luan correct a rule the brain learned", for reviewers A and B. It is the second slice of
`DESIGN-1228-r2.md` (d1bc0d538d20) and changes nothing in it. Off in the same way. Stands on landing batch 20 (which holds
PR 257) and the web lookup's branch (PR 270).

## 1. The rule of a group

A group (`pairs.v1`) hears one answer from each of its two parts and has learned what each pair of answers means. So its
rule is a table with four rows, and Luan corrects one row:

```
correct both: every yes no = yes     (first question yes, second no: the answer is yes)
```

He says yes and no, in the order of the parts. **Only a group whose parts are web questions can be corrected.** A group whose
parts are recipes is refused by name (`RULE_RECIPES`): it has never-taught texts, and they must be asked too, each with
what its parts really say, under the same four conditions. That is due with the first try on such a group (A and B).

It is the same `correct_rule`, with the same four conditions, the same undo and the same journal row. Three things differ:

1. **The case is the pair, not words.** The row in the journal also holds what the two parts said on each saved text, so a
   replay needs no part, no web and no clock.
2. **New texts.** A group of facts has no held-out texts. So each saved text is asked with the three pairs it was not
   taught with. With 16 saved texts that gives 12 new questions in the case and 36 outside it.
3. **Later checks.** The mark of a group records its answers, and the check at every retirement compares with them. From
   now on it compares with the corrected answers. Without this, one correction would have stopped every later retirement
   of a unit.

A web answer that used the old rule opens again by itself, because it names the recipe it came from. A single answer of a
group stays refused by name (`CORRECT_COMPOSITE`): for a web question Luan has his own word already.

The refusal of such a retirement says how many of the group's answers a correction gave (`corrected`). A retirement that
passes writes the closed row it always wrote; the correction's own rows stand before it in the journal.

**Practice** (`look-groups.py.txt`, used seeds 9900 to 9903, rows in `rows/groups-9900-9903.jsonl`, never evidence). Each
seed set the brain and the order of the lessons. All four rows of the rule on each of the four brains:

| | |
|---|---|
| corrections taken / held back | 16 / 0 |
| lessons | 2 to 20 |
| new questions of the row that followed | 12 of 12, each time |
| other new questions that changed (limit 3 of 36) | 0 in twelve, 2 in three, 3 in one |
| sentences nobody taught that followed, in the row | 16 of 16, each time |
| the same sentences with other pairs that changed | 2 of 48 in one, else 0 |
| taken back exactly | 16 of 16 |

The new questions show the rule of the pairs. They do not show that a new sentence follows; the sentences nobody taught are
read in this practice only, not at each correction. One correction took 4 to 5 seconds here and 18 with other work on
the machine. An E-STOP would wait that long, and so would it for a full look: both belong to point 2 of section 6 (r2),
due before live use.

## 2. Who calls `look_again`

`web_think.look_if_due(brain, looked, now)` holds the signed rule: it looks when a **new** word of Luan's or a new inbox
answer waits, or one hour after the last look. A look that failed counts as a look, and a file that it did not take does
not count as new, so neither is tried again in every cycle. Never while the brain practises, a trial is open or it has a fault. Never without
the lookup's own switch, which stays Luan's.

It is built and tested, and `learn_daemon` does **not** call it yet. The dormancy row of `web_think` allows a live caller
only after the web test has passed and Luan has said yes. Then it is one line per cycle, and its dormancy row goes.

## 3. Not built: Luan's word as a saved text once a recipe exists

Dropped, 2026-12-28, A and B agreed. This replaces owed item b of r2, which stays as signed. When a recipe exists for a line
that Luan answered himself, his word already wins over every other answer to that question, and the item step or the rule
step corrects the recipe. A third way in would teach the recipe from words he said about one question, without his asking.

## 4. Signed

A and B signed the first version of this text (617f1b290535) for web groups, 2026-12-28. This version adds what they asked
for: the refusal of recipe groups, the red half of the retirement check and its count, the look that failed, the
practice on four brains, and section 3's dated line.
