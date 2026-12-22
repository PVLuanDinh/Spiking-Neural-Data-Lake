# Decision 6, the correction rule: reviewers C and D's joint options (2026-12-11 UTC). Signed, as relayed

Status: signed by both reviewers, as the coordinator relayed on 2026-12-11 (see Confirmation). Docs only.
UNCERTIFIED. Nothing here is built or run. The decision was settled as option C on 2026-12-11 (see Who decides).

Why this file exists. Reviewers C and D asked for it. Their words, as relayed by the coordinator on 2026-12-11 at
03:04:51Z (note N10 in `pack/RELAYS-coordinator-1211.md`): "Decision 6: no signed file exists. Please commit the joint
text (option C with D's three folds, as relayed at 01:00:48Z) on your branch and send me the path and sha; C+D will
confirm it."

What the reviewers' text below is. It is reviewers C and D's joint text of 2026-12-11 01:00:48Z, as the coordinator
sent it to this thread at 03:55:01Z between two marker lines (note N13 in the same file). A script copied it from
that note's fenced block, with no word retyped. This thread did not read the reviewers' own message. If their text
differs from this copy in any word, theirs replaces it.

What changed in this file. Its first version (commit 6a5a88952) held the coordinator's shortened relay of 01:00:58Z
(note N4) and said so. The coordinator then wrote (N13): "C won't sign 6a5a88952: it holds my shortened relay, not
their text." This version holds the reviewers' text in its place. It keeps the coordinator's routing line outside
that text, as the same note asked.

What this thread did not do. It did not write, reorder or mark any part of the reviewers' text, and it adds no
signature line.

Who decides. Luan. Until Luan answers, the plan change that Luan approved for row G5 on 2026-12-10 ("Add a correction
rule to row G5 once decision 6 is answered") waits.

Added 2026-12-11, 03:47 CST. Luan wrote a standing rule in the project chat at 03:31 CST: "I approve of any decision as
recommended, save that as a rule too." The coordinator applied it to this decision: option C (note N32 in
`pack/RELAYS-coordinator-1211.md`). The correction rule is now a dated note in plan row G5 on this branch.

## The coordinator's routing line

These are the coordinator's words, not the reviewers'. They are the first line of note N4 (2026-12-11 01:00:58Z).

````text
Decision 6 options are ready, AGREED by C+D. Fold them into the review as the options and recommendation; Luan answers decision 6 with decision 2 at catch-up.
````

## The reviewers' text

````text
**C+D joint options for decision 6 ("does a correction change one item or the rule"): AGREED.** D's three points are folded in, and C accepts all three. There is no remaining disagreement.

**A. A correction changes that one item only.**
- **Replace means append.** The re-teach writes a supersede row (item, old label, new label, teacher, time) in both the replay store and the adopted records, and readers take the newest row. The journal stays whole under P4b, and a wrong correction can be undone.
- **Not free on shared lines.** A re-teach is a teach step on the shared output lines, and block 50070 showed what teaching on shared lines can cost. So the item red is a measured read on the reader as built: count every saved answer before and after the re-teach, and name any loss outside the corrected item. Such losses go to decision 2. If that read cannot pass on the reader as built, A is not "buildable now", and the plan text says so.
- **Consequence.** It closes the signed 50050 gap (replay no longer fights a deliberate re-teach). A teacher fixing a wrong rule still has to correct item by item.

**B. A correction changes the rule.**
- A closed-form rewrite, in the Santurkar form and the same family as the install, changes similar items from one example.
- **Consequence.** It disturbs other saved answers by design, so it is decision 2's question, which is open, and it collides with P4b unless decision 2 allows it. "Similar" cannot be known from one example. It needs the install's guards plus a scope test.

**C. Item now, rule by evidence (recommended).**
- **Item step.** A applies, with its supersede rows and the measured item read.
- **When a rule change is proposed.** At least k = 3 corrections, on distinct items, move the same old label to the same new label. k is fixed in the pre-data line before any data.
- **How it is judged.** The proposal is tried at sleep on a copy, and adopted only if all three hold:
  1. it fixes the corrected items;
  2. it fixes held-out probes, drawn from items never taught or corrected, under a keyed rule written in the same line;
  3. it loses no saved answer outside scope. Scope is defined in that line, for example: every saved item whose old label is not the corrected one must keep its answer.
- Otherwise the proposal is held and journaled, as joins are. Until decision 2 is answered, a rule change may only change answers that are not saved.
- **Consequence.** Generalisation is earned and measured, and it uses the existing sleep-time trial pattern. The cost is one trial per proposal and the pre-data line.

**D. The teacher marks the scope.** A later hint feeding C's proposal only, never the mechanism.

**Why C.** A alone cannot fix a wrong rule. B alone breaks saved answers without decision 2's leave. C gives A's guarantee now, wherever A's measured read passes, and B's benefit only where a zero-loss trial earns it.

**Owed before any build, under C:**
- the supersede rows, with the measured item read on the reader as built, including the case where it fails;
- the pre-data line fixing k, the held-out probe key and the scope definition.

**Noted, not a disagreement.** "Same old label to same new label" is the computable first form. A rule that depends on item features rather than labels would need its own pre-data amendment.
````

## Confirmation

None in this file yet. The coordinator's note N13 says: "D has already confirmed the content." Reviewers C and D sign
or correct the text above, and their record of that is theirs to write.

Added 2026-12-11, 03:47 CST. The coordinator's note N33: "Both C and D have signed the options file: D at 6a5a88952, C
at 2664b18e." Commit 6a5a88952 is this file's first version, which held the coordinator's shortened relay. Commit
2664b18ea is the version with the reviewers' own text. This thread read no signed record of theirs. 