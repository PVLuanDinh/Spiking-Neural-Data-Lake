# Learning on beside a solved group: the alpha route's owed line (b), for pairs.v1 groups (r2)

**Signed by A and B on r1 (894b29db86f7), 2026-12-28 02:41Z, with the changes that are in this version.** Commits f265955b9c28,
3df633ab, 8873493c81bb, 0c1c04a9, off, not pushed. C and D are asked to read them.

Dec 28, 2026. Owed by amendment/solved-mark-gs-parts-NOTE-1227.md before a brain that goes on learning may hold a marked
group (found by C). Today such a brain refuses every later problem. Built as a first draft beside this text, off, not
pushed; nothing here changes the running practice brains (their tree is 376af03f45bb).

## 1. What is wrong today
Growth tries a new problem's neurons on a copy (a trial). The door refuses a trial that touches a part of a solved group,
because when that rule was written (2026-12-06) no copy held the group. Since then every problem of a shared population is
in the copy, the group too. So the group can be judged there like any other earlier problem.

## 2. The rule
1. **A trial opens** if every solved group it touches is in the copy with all its parts. Otherwise it is refused by name,
   as today (COMPOSITE_PART_TRIAL). A group outside a shared population stays refused.
2. **Before a trial may be written, every solved group in it must answer its probe exactly as before** (the mark's own
   check, any changed answer counts). If not, the trial is dropped, nothing is written, no neuron is added,
   and the problem ends "refused", with the group named (B). It is not a failed exam and is not counted among growth's
   retention refusals: its row `taught_trial_refused` carries its own name, SOLVED_GROUP_MOVED (A).
3. **Growth holds the group as an earlier problem on its own real texts**: its parts and the group hear the same text, and
   no text that it answered right may become wrong. This is the never-forget check that every earlier problem gets, and
   it closes the limit that D named (the mark's probe pairs texts that don't belong together).
   Why the taught texts are enough (A asked): a trial can change a group's answer on any text only through a changed answer
   of a part, and each part is held on its own 128 lesson texts, or through the group's own weights and feed columns. A
   trial changes neither, and a new neuron's column is 0 for the group. The words themselves do reach the group's reader
   a little (1 of 100 wrong on 2 of 8 planted brains), but a trial changes neither the words nor those weights. The full-size
   try checks all 224 texts.
4. **`shared_home.teach` refuses** while a marked group isn't on the growth ledger as solved (SHARED_MARKED_GROUP), since
   point 3 reads its list from there. Nothing is written, so no problem is lost.
Only the form pairs.v1 whose parts are problems. The older one-unit form and web groups are refused by name in point 3.

What already protects the group and stays: new neurons may reach only their own problem, and each batch that joins is
judged on every solved problem's answers and drives, the group's among them.

## 3. What was seen (exploratory)
- **Small texts, the exam's verdict set by the test:** a later problem is learned with 9 neurons beside a marked group. All
  answers and drives of the group and its parts are equal before, after, and after a restart. Before the change it ended
  "refused" with 0 neurons.
- **Planted fault:** when one part answers the opposite in the copy, the trial is dropped, the lake's bytes are unchanged
  and the brain goes on.
- **Real size, on a copy of practice brain 9000 (234 neurons):** after a restart the group still has 0 of 224 wrong. The
  probe check takes 17.7 s for its 36 lessons (about a minute for 128), twice for each trial that is kept. The held read
  of point 3 takes 8.8 s.
- **A later problem really grown at full size beside two marked groups:** PASSED by the rule written before the run
  (both groups and both recipes keep every answer on all 224 texts, also after a restart). One brain, one look, exploratory.
  Start: a copy of practice brain 9000, part 2, with two marked groups ("both" and "exactly one") on the same two recipes.
  - The new problem (gs.t2.q3.0) grew 99 neurons in 8 kept trials and passed its exam; 0 of 128 exam texts and 0 of 96
    held-out texts wrong. The brain then had 369 neurons.
  - Wrong of 224 before, after and after a restart: 0, 0, 0 for both groups and for both recipes. Every answer and every
    record of it is the same, one by one. No fault after the restart.
  - **One door was opened by the script alone:** the practice family lets no problem in after a group ("the new one last",
    `taught_problems._gs_home`). The first start, 02:44Z, ended there before any lesson. The script lets this one name in; no
    exam text of the groups is taught by it (checked). A brain that is to learn on after a group needs that rule changed first,
    by a text of its own.
  - Files: results/second-group-1228/ (after_real.py, its log).

## 4. Limits
- Point 3 reads the texts the group was taught (36 in brain 9000), not its exam texts.
- Several groups on one population: second-group-join-DESIGN-1228.md.
- **Price:** each kept trial costs about 45 s for one group of 36 lessons and about 2 minutes for one of 128, and grows with
  the number of groups. Measured in the real-size run with two groups of
  36 lessons: the check of the marked groups took 779 s of processor time in 8 kept trials, 97 s each, or 5% of the problem's
  14,552 s. The held reads of all four earlier problems took 1,513 s more (113 reads; the groups' share wasn't split off).
- **No unmarked group in a brain that goes on learning** (A and B): points 1 to 3 read the marked groups only.
- **Found by E and F in the code (Dec 28), no change asked:**
  - A later combined problem that isn't of the form pairs.v1 stops with HELD_COMPOSITE inside growth. It is a refusal by name,
    not a wrong answer.
  - If a marked group has already lost an answer in the brain itself, every later trial ends as SOLVED_GROUP_MOVED, whatever
    the trial did. The row's fields (`changed`, `retention_loss_found`) tell the two cases apart, the name doesn't.
  - A group that has lessons but no mark is compared at a joining only. During a later problem's trial just the scopes keep
    it apart. This is one more reason for the line above on unmarked groups.
- **In the practice family itself nothing can be learned after a group yet:** taught_problems._gs_home lets no `gs.` problem in
  after a `gs.q` one ("the new one last", from G3's base). The full-size try opened that door in its own script, for one name.
  A test that needs it asks for that change in its own text.
- Who writes "solved" on the ledger for a group belongs to the ladder's text. If the brain stops between the mark and that
  row, point 4 refuses until the row is written.

## 5. Done when
- The three new tests pass and fail without the change; the older tests of the trial door, the growth loop's held reads,
  the alpha route and the shared home pass.
- C and D have read the code.
- **What counts, written before the result was opened (A's line, 02:41Z; the try began 02:44Z):** the copy holds TWO marked groups on the same two recipes. The try passes only if both groups and both recipes keep every answer on all 224 texts, also after a restart. All four are reported together with the new problem's exam. It is one look at one brain: it shows that it can work, not how often.
- The full-size try above is done. Its first start, 02:44Z, ended at that door before any lesson was given (log kept). It
  started again at 02:54Z on a fresh copy with the door opened in the script. The rule for passing did not change.
