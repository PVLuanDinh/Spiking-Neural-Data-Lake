# The brain grows the group that hears two answers: DESIGN r2

Dec 27, 2026. It builds the first line of section 4 of `two-answers-group-DESIGN-1227.md` (r3, signed, unchanged): "Units born through the admission door, their number fixed." Switched off, scratch homes only, exposed seeds only. No counted run follows from this text. r1 (sha 0a20e82622b2) had a yes from A and B to all four questions with eleven terms (`reviews/pairs-group-born-r1-JOINT-1227.md`). They are in here, marked T1 to T11.

## 1. What the reading found
- **Batch by batch doesn't fit.** `admit` marks every new unit as one that may learn to vote. The form `pairs.v1` refuses such a unit (C saw this). Half a group is no group either: all four pairs must be there when it joins. Changing `admit` would be a change to the core.
- **Born whole at the bind (T1) fits without any change to the core.** The 36 units get their place and label from the same function as every grown unit (`make_admission`: `place_labeled`, then `require_admissible`). They are written to the ledger as births, paid for from the problem's own budget, and then the problem is bound with `population_origin: "born"`. That bind already checks that each unit has a real birth row in this lake, that the rows belong to this problem, and that every birth is paid for.
- **It is not "admitted" (T1).** What `admit` does and this path doesn't: the door spends the ticket (here `grow_pairs` spends it, against the rows in the lake), and every other solved problem is read once more on a staged copy before anything is installed (here a test compares those reads before and after). The group can't grow past 36.

## 2. The practice try (exploratory)
Programs and results: `code/two-answers-try/born/`. Seeds 9900 to 9907, all exposed. The answers of the two parts were given by hand. 24 lessons, 25 rounds, taught through the brain's own door. Beside it, the same units placed by hand got the same lessons in the same order.

| Rule | Born: wrong of 224, 8 seeds | The same answers as by hand | The same after a restart |
| --- | --- | --- | --- |
| "Exactly one of the two" | 0 on all 8 | 8 of 8 | 8 of 8 |
| "Both" | 0 on all 8 | 8 of 8 | 8 of 8 |
| "First yes, second no" | 0 on all 8 | 8 of 8 | 8 of 8 |

- One run was stopped between the births and the joining. After the restart the group was joined from the births that were already there: 36 births, not 72.
- **On a brain where all problems share one population** (seed 9900, 12 rounds): one born group works, 1 of 224 wrong, the same after a restart. **A second group is refused at its joining.** The check asks if the new units could fire on the first group's texts, and doesn't look at which reader they may reach. `admit` does look at that. In this try the refusal came only after the second group's 36 births. As built now it comes before (T5).
- After r1, in the tests: a shared population with two problems that were grown and solved there (small texts, the exam's verdict set by the test). One group joins, both old problems' held_out records are the same, and an ordinary problem still grows there by `admit` (T3).

**What it means, plainly.** Born and placed by hand give the same answers because the wiring is the same. The brain follows a written rule for this wiring; it doesn't discover the pairs. What is new: the brain makes these units itself, they are paid for, they have birth records, and a restart keeps them.

## 3. What is built
One new file, `growth/pairs_group.py`, off: nothing calls it.
- `PAIRS_UNITS = 36`: nine units for each pair, every ninth unit inhibitory, as in all growth here. Fixed, so there is no stop rule and nothing to tune.
- `pairs_factory(brain, start)`: the caller's reader without units (`start`), with the 36 units, their feed (`join_law_ordinal.v3`) and their two connections each. It moves here from the test file, so tests and growth use one wiring.
- `grow_pairs(brain, start, seed)`; `seed` places the units, with the site of all growth here and `DENSITY_ASSUMED_PER_MM2` (T7):
  1. **What the bind can refuse is asked before the first birth (T5),** because birth rows can never be removed. In this order: the living home; a stopped brain; a problem that is already bound; a part that isn't bound; **a part that is a recipe and isn't solved (T6)**; another teaching key than its parts; a problem that isn't open on the ledger; fewer than 36 units left in its budget; other parts than the ledger opened together; and then the bind's own form check, its joining and its silence check, tried with the units as hand-placed and taken back whole.
  2. Births (36 rows, one batch), one spend row (36 units, 0 evaluations: nothing was searched, T4), the ticket, the bind. The number of evaluations of the pair search goes in the result of the run, not in this row.
  3. **Stopped in between:** when all 36 births are there and paid for, the next call joins those and makes no new ones. When only some are there, or they aren't paid for, it is refused by name, by the check that all growth uses, and **that problem stays closed for good. In a counted run that is a machine fault, never a loss and never a silent repair (T8).**
- **A web group** (`composite.web`) isn't covered by T6: its parts are questions. The function says so and marks nothing (T11).
- On a shared population the birth rows carry the scope `[this problem]`, as the units of `gs.` problems do.

**When it may be called** is not decided here. The order "a known recipe, a new reader, old answers, only then new neurons" stays that of the signed old-answers text. This function never opens a problem and never adds budget.

## 4. What counts as working (`tests/test_pairs_group.py`)
1. A born group learns the three rules from 16 lessons, at most 1 of 64 wrong, and gives the same answers as the same group placed by hand.
2. After a real restart in a new process: the same units, the same answers, the same held digest.
3. Each refusal of step 1 leaves the ledger byte for byte as it was and the brain running.
4. Stopped after the spend row, then called again: 36 births in all. Stopped in the middle of the births, or before the spend row: refused by name.
5. A changed birth row, or one of another problem, doesn't join.
6. Two groups on a brain with separate populations: the second one changes no answer of the first.
7. On a shared population with two grown and solved problems: one group joins, their held_out records and all their answers stay the same, a second group is refused with the ledger and the population as they were, and after that an ordinary problem still grows by `admit` (T3, T5).
8. The web read (`work_out`) works with a born group as with a hand-placed one. The solved mark is written by hand in that test (T11).

## 5. What this does not show
- That the brain needs neurons for this, or finds the pairs itself.
- Parts that are real recipes and sometimes wrong. That is the old-answers test.
- **36 is fixed for the web test and for parts 1 and 2 of the old-answers test (T2).** In those two parts the units of the step groups are printed beside it. That 99 did no better was tried on one rule only ("exactly one").

## 6. What blocks later use, settled in its own dated text (T9 to T11)
- **Old answers, the parts (T9).** A composite's parts must stand in `tp.PROBLEMS`. E1 and E2 are `gs.` problems and stand only in `GS_PROBLEMS`. As built, that test can't form this group. Owed before its practice.
- **Old answers, the ladder (T10).** One problem takes one bind, and nothing undoes it. If the rung "new reader" has bound the problem, `grow_pairs` refuses. If the group's one exam fails, no later rung can start, and 36 of the 135 units stay spent. The ladder's text settles it, for example with a copy for each rung. Owed before its practice.
- **The web test, the solved mark (T11).** `work_out` takes only a solved group, and the mark needs two solved parts. Nothing can solve the two web lines. Owed before the web test: what counts as a ready part when its answer comes from a record.
- **More than one group on a shared population (T3).** The joining check in `engine/brain.py` has to look at the scope, as `admit` does. Until then each later test's text says "one such group per brain".

Owner of all four: the architecture thread. Decided by 2027-02-28, and each before the run that needs it.

## Signed
The text above, sha256 4c3dd0755e88, was signed by reviewer A (2026-12-27 14:51Z) and by reviewer B (2026-12-27 14:51Z). B's signature holds for a later sha when only wording or code fixes change and the eleven terms stay as they are. Both asked for two things of the code, and `tests/test_pairs_group.py` compares them: the trial before the births gets the same unit ids, feed, scope and birth rows as the bind, and a trial that fails halfway leaves every file and the brain's saved state as they were.

## After signing (reviewers C and D's reading of the code, 2026-12-27)
- **Section 3, point 1.** The bind's door also refuses while the brain has a problem that could not be restored, a bracket that was left open, an open bracket or an open trial. `grow_pairs` asks for all four before the first birth, for any problem and not only this one (`PAIRS_BUSY`).
- **Section 3, point 3.** "The next call joins those" is not always true on a shared population. When another problem grew there after the stop, the units' ids are too low to join. The next call is then refused by name, writes nothing, and the problem stays closed for good, as T8 says for the other stops.
- **A call that finishes earlier births takes its `start` as given.** The units must match their birth rows, but nothing checks that the rest, such as the web lines or the seed, is what the stopped call was given.
