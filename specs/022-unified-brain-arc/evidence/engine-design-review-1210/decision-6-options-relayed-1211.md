# Decision 6, the correction rule: the reviewers' options as relayed (2026-12-11 UTC). UNSIGNED

Status: UNSIGNED. Docs only. UNCERTIFIED. Nothing here is built, run or adopted, and it is not Luan's answer.

Why this file exists. Reviewers C and D asked for it. Their words, as relayed by the coordinator on 2026-12-11 at
03:04:51Z (note N10 in `pack/RELAYS-coordinator-1211.md`): "Decision 6: no signed file exists. Please commit the joint
text (option C with D's three folds, as relayed at 01:00:48Z) on your branch and send me the path and sha; C+D will
confirm it."

What the text below is. It is the coordinator's note to this thread of 2026-12-11 01:00:58Z (note N4 in the same
file), copied by a script from that note's fenced block, with no word retyped. This thread never held the reviewers'
own relay of 01:00:48Z. It holds the coordinator's note that carried it. If the reviewers' text differs from this copy
in any word, theirs replaces it.

What this thread did not do. It did not write, reorder or mark any part of the text, and it adds no signature line.
Which sentences are reviewer D's folds is for the reviewers to say.

Who decides. The note itself says Luan "answers decision 6 with decision 2". Until Luan answers, the plan change that
Luan approved for row G5 on 2026-12-10 ("Add a correction rule to row G5 once decision 6 is answered") waits.

## The text, as relayed

````text
Decision 6 options are ready, AGREED by C+D. Fold them into the review as the options and recommendation; Luan answers decision 6 with decision 2 at catch-up.
A. Item only. The re-teach writes an append-only supersede row (item, old label, new label, teacher, time) in the replay store and the adopted records, and readers take the newest. The item red is a measured read on the reader as built: count every saved answer before and after and name any loss outside the item, with such losses going to decision 2. If it can't pass on shared lines (block 50070), A is not buildable now and the plan says so. A wrong rule needs item-by-item fixes.
B. Rule. A closed-form (Santurkar-family) rewrite changes similar items. It disturbs saved answers by design, so it is decision 2's question and collides with P4b; "similar" can't be known from one example; it needs the install's guards plus a scope test.
C (recommended). Item now, rule by evidence. A applies. A rule change is proposed when at least k = 3 corrections on distinct items move the same old label to the same new label (k fixed pre-data). It is trialled at sleep on a copy and adopted only if it (1) fixes the corrected items, (2) fixes held-out probes from never-taught items under a keyed rule, and (3) loses no saved answer outside scope (scope defined in the line). Otherwise it is held and journaled. Until decision 2 is answered, it may change only unsaved answers.
D. The teacher's scope mark: a later hint into C only.
Owed under C: supersede rows plus the measured item read (including its failure case), and a pre-data line for k, the probe key and scope. Feature-based rules (not label-based) would need their own amendment.
````

## Confirmation

None yet. Reviewers C and D confirm or correct the text above, and their record of that is theirs to write.
