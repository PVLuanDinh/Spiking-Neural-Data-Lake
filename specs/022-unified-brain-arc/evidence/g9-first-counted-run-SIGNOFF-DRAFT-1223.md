# G9 first counted run: open items and the text to sign (2026-12-23, r9, SIGNED by C and D, screen ON HOLD, pre-data, UNCERTIFIED)

Not a pre-registration: this file registers no run and no seed. What it proposes takes effect only by a dated line in
`g9-campaign-prereg-DRAFT.md` (RC, "the plan text" below), after C and D sign. No dev or counted seed is claimed, drawn or
read here. Values are in `g9-item4-values-DRAFT-1217.md` r8. Sections 1-1c were written on main 8480739d5. Batch 3 (PR 158) is on
main since (9af75ae4d); batch 4 (holds PR 102) and PR 169, the growth fix, are not.

**Who signs.** Reviewers C and D, as RC names them (S0 of r1 is dropped). Items marked Luan are not a reviewer's to
settle. r2 folds D's rulings on r1 (d32a2eb5a), the T131 owner's three additions, and a fixture check (section 1b).
r3 (17f8c69f2) folded D's second round and D signed it; `k_max` stays 3. **r4 changes the main contrast**, as A and B both
recommend (their answers of 2026-12-23), so r3's signature does not carry over to S3, S4, S5, S7 or S10.
r5 folds A's, B's and D's answers on r4 (7ea00f521). D signed S3 and S4 there and confirmed the .25 margin; r5 changes one
sentence of S4 ("every arm except A5"), so D confirms that line again.
**r6 takes in the growth rulings on PR 169 (cee269208; A, B, C and D confirmed). It changes S1, S3-S7, S9 and S10, so no earlier
signature carries over to those lines.** Section 1d says what changed and lists six questions for A and B.
**r7 folds C's and D's joint rulings on the margin, the stop rule and the planning rates (both signed those, on r6), and B's answers to the six
questions.** r8 folds A's answers (A agrees with all six as r7 had them, section 3b included) and D's two edits. **A, B, C and D have now ruled on every open
point.** r9 adds D's wording for S1, S4, S5 and S7, on which D's signature of r8 depended; D signed S2, S3, S6, S8, S9 and S10 as they stood. **C and D signed
S1-S10 of r9 on 2026-12-23** (at 1bc6f2f08). A signature does not lift the hold.

**HOLD, 2026-12-23. No screen may start.** The hold is now tied to one event: the verdict of the growth confirmation (plan r4, PR 169).

| Verdict | G9's screen |
|---|---|
| PASS, and the stop rule below does not apply | the hold lifts, by a dated line here, once the sizes are filled from its measured rates and S1-S10 are signed |
| **PASS, but under the stop rule** | **the screen does not start** |
| NOT SHOWN or FAIL | the screen does not start on this growth law |
| VOID | the hold stays |

Why there was a hold: an offline forecast on exposed seeds (`g9-offline-need-forecast-1223.md`, confirmed by B) gave N0 3 of 8 and A0 0
of 8 on c1d under the old growth law. The text can be reviewed now; the sizes cannot be signed before the verdict.

**The stop rule (C and D).** Even after a PASS the screen does not start if, on the confirmation's 84 main seeds of the problem that passed, **either** holds:
- learned is right on **46 or fewer**. Its one-sided 80% lower limit is then at most .496, under the .5 that A0 must beat (47 gives .508);
- learned's **net lead** over the confirmation's own "no units" arm (control 1, which restarts) is **21 seeds or fewer**: seeds learned got right minus
  seeds "no units" got right.

The record gives both counts and the scale (this problem, 135 units, this teaching budget) and reads: "growth helps, but this growth law is too weak for G9".
That says nothing against need. A true .5 engine is stopped 84% of the time, .6 19%, .7 0.2% by the first line alone (C). At the rates the
confirmation was sized for, .35 against .125, it can pass and G9's screen would still almost surely not start.

## 1. The finding that changes the order: with today's settings A0's growth cannot change an answer

The r1-r3 values registered every grown unit's `feed` column as 256 zeros, citing R1.14. R1.14 bars only an
awake-tick feed and says posed reads DO use the actor-carried feed. A posed answer is `learner.respond(features)`, and
grown units enter `features` only through that feed (`posed_problem.py`, `_turn_features`); the return rows feed the
units, not the reader. So with zero columns A0, A5 and an arm with no growth give the same answers, and the headline
contrast is null by construction, whatever the seeds.

Checked on fixture seed 9900, ii.xor, 135 grown units, 16 validation probes, units removed against units present:

| feed columns | probes where a grown unit fired | probes where the reader's input changed |
|---|---|---|
| zero (r1-r3) | 16 | **0** |
| the join law (`join_law_feed_column`) | 16 | 12 |

Script: `g9-zero-feed-check-1223.py.txt` (arguments `zero`, `law`). A fixture check of the path on a 15-epoch pose, not
a score; it says nothing about c1d or about benefit. Main refuses a non-zero column outside pytest; the script sets
pytest's marker to plant one. The legal route is PR 102's `feed_law=` block (`join_law_ordinal.v1`, scratch
homes only), which `G9Arm`'s pose can pass through unchanged once batch 4 is on main.

**Caution on size.** The v1 reach read (PR 102, seeds 9380-9387, UNSIZED) moved features on 8 of 8 seeds for
ii.xor -> c1d but answers on only 1 of 8. That was carry between problems with no re-teaching, so it is not A0's case, but
it warns that the effect on answers may be small. The dev block therefore gets a reach stop (S5).

The fix is part of `g9-need-patch-1223.patch.txt` (section 1c): `G9Arm` refuses a pose on any non-fixture seed without a
`feed_law` block (`G9_FEED_ZERO`), and builds **N0** as the one named exception (A0's pose with every column zero; a fed
N0 refuses `G9_N0_FED`). Its tests pass on a scratch merge of main 8480739d5 and 085bf9b6b
(which holds PR 102 b796e73db). It is a proposal for after batch 4, not on any landing branch.

## 1b. Fixture check of c1d with the new reader: it runs, and growth made no visible difference on two seeds

Scratch merge of main, 085bf9b6b and batch 3 (d6ee24f25), conflicts resolved by hand, so not a certified tree. Exposed
fixture seeds 9900-9902 only. Reader `event.v1/raw`, rule `label_margin_v1`, join-law feed. **Not a G9 result:** 3 seeds,
and 1 epoch per attempt instead of the registered length.

| seed | arm | loop state | teaches | units | held-out `future` right | same, units silenced |
|---|---|---|---|---|---|---|
| 9900 | A0 | SOLVED | 64 | 18 | 36 of 48 | 36 |
| 9900 | A0 with zero feed (growth cannot act) | SOLVED | 64 | 18 | 36 of 48 | 36 |
| 9900 | A5 | SOLVED | 128 | 18 | 36 of 48 | 36 |
| 9901 | A0 | UNSOLVED at 15 attempts | 480 | 135 | 36 of 48 | 40 |
| 9902 | A0 | SOLVED | 192 | 54 | 48 of 48 | 48 |
| 9902 | A0 with zero feed | SOLVED | 128 | 36 | 48 of 48 | 48 |
| 9902 | A5 | SOLVED | 160 | 54 | 48 of 48 | 48 |

(9901's other two arms did not finish inside the 580 s limit.)

- **The combination runs** past the second attempt, with no fault: reader, rule, feed law, grower and fresh growth.
- **c1d may be the wrong problem.** On both seeds that finished, the loop solved with growth unable to act, and A5 got the
  same held-out score as A0. If this holds on more seeds, c1d cannot show that growth helps, at any
  number of seeds. "A0 with zero feed" is the arm S5 now calls N0.
- **By the held-out definition S5 uses, only 9902 is solved**, by A0 and A5 alike. 9900 stopped on its validation items
  with 36 of 48 held-out right. So c1d could also fail the screen the other way, with A0 under its own bar.
- At the proposed 26 epochs per attempt, A0 on 9900 stopped SOLVED (validation) on its first attempt: 832 teaches, 9 units.
- **The teach cap is real.** With `teach_cap` 40 the second attempt is refused (`POSED_TEACH_CAP`); a cap above 12,800
  is refused at bind. The count carries across attempts and growth does not reset it.

Scripts and rows: `g9-c1d-fixture-1223.py.txt`, `g9-teach-cap-fixture-1223.py.txt`, `g9-c1d-fixture-rows-1223.txt`.

## 1c. Second finding: today the engine grows before it tries (reviewer B, confirmed)

Row G9 says "The brain attempts with its weights. On failure, G3's loop grows". With `diagnosis=False`, which every
counted pose uses, `GrowthLoop.run` calls `_grow()` before the first attempt. Section 1b shows it: 18 units on a
second-attempt solve. So A0 as built cannot show growth **on failure**, and it always grows on a problem that needs none.

The patch adds `attempt_first=True`: one attempt before any growth step, once per problem. **The adapter accepts an attempt
with no units** (tested on ii.xor, fixture seed 9900). A5 admits its units, then gets the same one extra attempt, so every
arm has 16. The default stays off, so nothing else changes.

| Patch check | Must fail when |
|---|---|
| `G9_GROWS_FIRST` | a non-fixture pose does not set `attempt_first` |
| `G9_GREW_UNASKED` (off under r6, section 1d) | a problem is solved at the first attempt and a unit was added |
| `G9_FEED_ZERO`, `G9_N0_FED` | an arm other than N0 has zero feeds; N0 has any feed |
| `G9_N0_SHORT` | N0 is unsolved and stopped before its full teaching budget |
| `G9_N0_UNITS_ANSWER` (row VOID) | any single N0 answer differs with its units present and silenced (answers compared, not counts) |

Each fires on a planted case; the order test also shows today's order (grow, then attempt) with the switch off. Tested on a
scratch merge of main and 085bf9b6b (holds PR 102): the arm file's 24 tests pass, and 166 older tests of the loop, grower,
adapter and row pass. 20 older tests fail there **with and without** the patch (byte-exact and census checks). It applies to that
merge, not to today's main, so it goes in after batch 4 and needs its own review and battery.

## 1d. The growth rulings, and what they change for G9 (r6)

**The rulings, as given:** (1) a fixed teaching schedule, scored at the end, until a solved check passes its own test, because the engine's
check often cannot pass on the arms that matter; (2) amendment (o), the flat first budget, is for the growth confirmation only; BETA
stays unset and G9 chooses its own return rows; (3) the first attempt comes before any growth.

**What follows. Read from the code of cee269208 except where a run is named.**

1. **A fixed schedule means A0 always grows.** With no stop, A0 ends with 135 units after 16 attempts on every seed, also when its first
   attempt was already right. So this read cannot show growth **on failure** or **only when needed**. Withdrawn until a check has passed its own
   test: the red `G9_GREW_UNASKED`, the reading "growth was not triggered", the zero-unit tie with A5, and c1d as the "must not
   grow" problem.
2. **The loop has no such switch yet.** `GrowthLoop.run` ends when an attempt passes. G9 needs a small switch: every attempt's check is
   recorded, none ends the run, and the reader is **not** marked solved in between (a solved reader stops restarting, so the arms would
   get different teaching). Its test must fail on a planted pass that ends the run. Not built.
3. **Restart leaves almost nothing for A0 against A5 to show.** At each growth step the unsolved problem's reader goes back to its start weights.
   So A0's final answers come from its last 25 epochs alone, on all 135 units. A5 holds the same 135 units (the source reads only the taught
   texts and labels) and starts from the same weights, so **A0 at the end is A5 after its first attempt, apart from the order of the lessons**. A0 can beat A5 only if A5's 15 further attempts make it worse, or by
   luck of the lesson order. Neither is a benefit of growing gradually.
4. **Restart also takes teaching from N0.** N0's units never reach its reader, but each admission would still restart it: only the last 800
   of its 12,800 teaches would count. "Not solved without units **within this teaching budget**" would then be untrue.
5. **The planned effect is smaller than G9's margin.** The confirmation plans on .35 for growth against .125 for controls. That is a gap of
   .225, below G9's proposed .25, so at those rates the need leg fails at any size, A0 misses its own bar (above .5), and
   it reaches 6 of 8 in the screen with chance 2.5%. They are cautious planning figures, not measurements.
6. **c1d is a poor need problem here.** Random units solve it on 7 of 8 exposed seeds in the G3 thread's fit (`fit9.txt`), and no units on 3 of 8. The confirmation's
   main problem M1, (p and q) xor "the third word is an odd one", had 0 of 8 for each on the same exposed seeds, and planted units 7 of 8.
7. **Attempt first works on the new code.** c1d as a brain's first problem, exposed seed 9900, 1 epoch per attempt, units by the new
   source and feed: the first attempt ran with no units and failed, 9 units came, the second attempt passed, on a brain with the multi-problem port and on one
   without it. A pipeline check, not a score.

**Six questions, settled 2026-12-23 by A and B** (B's text: `/mnt/project-files/g9/reviewer-b-signoff-r6-1223/RULING-Q1-Q6.md`):

| # | Question | Ruling |
|---|---|---|
| Q1 | Can A0 against A5 still be a tested leg? | **No, not on this law.** Report the interval only: **no win and no tie**, because a tie needs its own margin and size (B; about 200 seeds by hand). "Better because gradual" needs a growth law whose reader keeps what it learned |
| Q2 | Does N0 restart? | **Both forms run and both gate** (B). A0 must beat N0 without restart, which keeps what all 12,800 teaches taught it, **and** N0 with restart, which differs from A0 in its units alone. Neither form supports the claim by itself: against the first, a win could come from restart; the second loses most of its teaching. **Neither is known to be the harder one to beat.** In A's offline model of M1, on 8 exposed seeds, the score without restart never changed after the first of 16 attempts, and it ended with 0 of 8 solved against 1 of 8 with restart. That is 8 seeds in a model, not the engine |
| Q3 | Which problem for need? | **M1, if the confirmation passes on it** (U if M1 failed admission). Its `gc.*` names are a closed list for the confirmation, so G9 needs its own registration line. c1d is dropped from the first read. S3 says what this repeats from the confirmation (B) |
| Q4 | Budget | **One problem only, first budget (52 units x 3 draws = 135).** This needs neither BETA nor amendment (o). Any second problem that grows waits for BETA's test or a G9 budget rule signed by A and B. With one problem no scope is needed, so G9 boots **without** the multi-problem port, as `g9_recut_run` does |
| Q5 | Return rows | **One per unit, from the label EXPLORE, in every arm.** No taught answer uses it. A delivered return signal anywhere in the row (teaching, reads, restarts, sleep ticks) voids it. The return path is then off, and the claim says it was not tested. This is G9's own choice, made for the same reason as the confirmation's |
| Q6 | Sharing random or shuffled units as a control? | **Not in G9's need leg.** The confirmation tests that the learned units beat random and shuffled ones; G9 cites it and does not claim it. The citation holds only for the same problem, feed, source and restart; otherwise those arms come back (B) |

**Owed elsewhere (B).** Growing only when the existing neurons cannot solve a problem is part of row G9. This text withdraws the claim and does not
answer it. It needs its own row: a solved check with its own test on fresh seeds. The one-pair check, read once at the end, is the candidate. The row is opened with the G3 growth thread (2026-12-23).

**For Luan, on the open question "must growth also beat A5 for the engine to count as done?"** If the answer is yes, this growth law
has almost no way to pass, however good growth is. That is a reason to decide it knowingly, not a reason for either answer.

## 2. Every open item

"Measure" = needs a measurement before the value can be fixed.

| # | Item | What sets it | Proposed value and basis | Signs | Waits for | Measure? |
|---|---|---|---|---|---|---|
| 1 | Feed columns, unit source, restart | PR 169 | feed `join_law_ordinal.v3`; source `column.v1`; restart `start_weights.v1` for A0, A10, A10T and one of the two N0 arms (Q2); none for A5 | C+D | the verdict; PR 169 on main | the confirmation is the measurement |
| 2 | Reader and teaching rule | R1.21 and its four conditions | `event.v1/raw` taught by `label_margin_v1` (S2). Labels, not reward: by reward this reader locked on one answer (GAP-1215.md). The 80 of 320 solves were label-taught | C+D; the T131 owner agrees to the reader | batch 3 on main | yes: conditions 3 and 4 |
| 3 | BETA | its own test | **none; not needed for one problem** (Q4). Amendment (o) is no precedent | C+D (the scope line) | nothing for one problem | yes, for two problems only |
| 4 | Problem | the need contrast | **M1 if the confirmation passes on it** (Q3) | A+B agreed; C+D | the verdict and a G9 registration line | the screen |
| 5 | Budget B and the teach cap | R1.11; `teach_cap_for` | 16 attempts x 25 epochs x 32 = 12,800 teaches, exactly the cap, **always spent in full** (S4). M1 uses c1d's texts and split, so the figures carry over | C+D | the fixed-schedule switch | no |
| 6 | Dev block, now the screen | R1.11, R1.21 condition 3 | 8 exposed seeds, N0 and A0 gate, A5 reported, rule S5 | C+D | items 1, 2, 5, 7, the patch and the seed line | it is the first measurement |
| 7 | Test values V1-V4 | values draft r8 | `t_post_g` 15 (the confirmation's), k 8, batch 9; return rows per Q5; `sleep_ticks` 10 (the G10 driver's default). **Return weight 0.2: the author's choice, no measured basis; without effect under Q5** | C+D | nothing | no |
| 8 | C-COST metric | V5 | mean ln(CPU A5 / CPU A0); favours A0 only if the 90% interval lies above ln 1.10 | C+D | nothing | no |
| 9 | Arms in the first read | RC 4.1 asks for every arm; 5 are built, N0 is prepared | N0 without restart, N0 with restart, A0 and A5. One seed each of A10 and A10T as an instrument check. No claim for any other arm | C+D | the patch | no |
| 10 | Pilot size | the SD-ratio rule | 17 seeds (80% upper bound at most 1.2 x the measured SD); 26 at 1.15, 10 at 1.3. It also measures the solve rates of N0 and A0 | C+D | the screen's go | yields the SD and the rates |
| 11 | Campaign size | need margin; R1.11's delta .05 for the other legs | **not proposed**; see the size tables below | C+D; **Luan** if above 69 (R1.11) | the verdict, then the pilot | **yes** |
| 12 | Seed block | R1.9 C4: inside 9000-9999 | **replaced 2026-12-24, see S9's dated line.** Was: screen 9080-9087 (inside G3's already-exposed dev range); pilot 9456-9472, or **9120-9136 directly** if the board's 9420-and-above reservation (AGN retest) stands. A repo search (main, batch 3, PRs 17, 46, 102, 161) found no use of any of the three. No campaign block yet | C+D on size, then the keeper | sizes signed | no |
| 13 | Pool size N | R1.8, R1.11 | 256 for the dev block and pilot, results labelled "N = 256". A campaign at 256 without the widening result is the plan's one owner value | C+D for the pilot; **Luan** for the campaign | the widening result for the campaign | yes, for the campaign |
| 14 | Never-forget guard | section 7 | (b): a dated waiver; the claim says decision 2 is not covered; `G9_SLEEP_MOVED_POSED` stays on | C+D | nothing | no |
| 15 | G-R9 (v) bound | PLAN row G9 | zero loss: each item right at solve is right after. Basis: Luan's never-forget goal. Used only with two or more problems | C+D | item 3 | no |
| 16 | Item 14a, transport | the plan text, section 6 | design (beta) for the campaign; no transport claim in the first read | C+D | nothing | no |
| 17 | i.S0C1 | R1.22 | not used: it gates only reservoir-crediting arms, none built | C+D | nothing | no |
| 18 | c1d needs growth | PR 161's text asks for it to be shown separately | **not answered by this read** if Q3 moves need to M1; PR 161's line stays open | A+B wording, C+D sizes | the campaign | yes |
| 19 | R1.3's planted checks, due **before the pilot** | R1.3; D's ruling | all present under other names, none to build (table below) | C+D | nothing | no |
| 21 | Main contrast | row G9, G-R9 (i) | A0 against N0 (S10). Proposed plan text in section 3b | A+B | their agreement on one text | no |
| 22 | Must growth also **beat A5** for "engine done"? | row G9 said yes until 2026-12-23 | **answered by Luan, 2026-12-23 15:23Z: "The open question: no".** Showing that growth is needed is enough; A5 still runs and is reported | **Luan** | nothing | no |
| 20 | Freeze | plan text, section 6 | freeze commit, selected battery, pinned hashes | C+D | items 1-10, 12-14 | no |

**Sizes for item 11: the need contrast. ON HOLD: .80 against .25 no longer rests on anything.** They are set again from the
confirmation's measured rates. Endpoint: seeds solved, every held-out item right (A). Its margin is its own, not
.05 (B). Paired test on the difference in solve rates, one-sided .0304, error rate held at every split of agreeing seeds;
arms assumed independent within a seed. Script: `g9-need-sizes-1223.py.txt`.

| Margin | A0 / N0 true solve rates | seeds, this leg alone at .8 power | seeds at the nine-leg power .9755 |
|---|---|---|---|
| 0 (any excess) | .80 / .25 | 14 | 23 |
| 0 (any excess) | .80 / .10 | 10 | 14 |
| **.25 (proposed)** | .80 / .25 | **39** | **70** |
| .25 | .80 / .10 | 17 | 30 |

What other true rates would need, this leg alone at .8 power (same test and script):

| A0 / N0 true solve rates | margin 0 | margin .25 |
|---|---|---|
| .875 / .05 | 8 | 11 |
| .70 / .05 | 9 | 19 |
| .60 / .05 | 12 | 33 |
| .50 / .05 | 15 | 62 |
| .35 / .05 | 27 | gap .30, not sized |
| .35 / .125 | 54 | cannot pass: gap .225 |

**Two contrasts must both pass (B, Q2), so each is sized at .894 power for .8 jointly.** The error rate needs no correction. Script:
`g9-need-sizes-r7-1223.py.txt`; arms taken as independent within a seed.

| A0 / each N0 true rate, margin .25 | one contrast | both |
|---|---|---|
| .80 / .25 | 39 | **49** |
| .80 / .17 | 22 | 32 |
| .80 / .05 | 13 | 16 |
| .70 / .17 | 43 | 56 |
| .70 / .05 | 19 | 22 |

The margin stays .25 (C and D, ruled before the verdict is known). M1 would be chosen because it passed, so its measured rates may be a little flattering.

Why .25: the smallest gap the screen lets through is 6 of 8 against 2 of 8, a difference of .5, and .25 is half of it. That is
a judgement for C and D, not a measured value. A's figure of about 16 seeds matches the zero-margin row. A0's own solve
bar (above .5, true rate .8) needs 20 seeds at .8 power and 37 at .9755; A gave about 22.

**Sizes for the mean-score legs.** The SD here is the **80% upper bound**, not the pilot SD; at 17 seeds the bound is about 1.2
times the pilot SD, so 69 is passed at a pilot SD of about .083. These sizes apply to A0 against A5 and the other mean-score legs.

| SD upper bound | full design (strictest of **nine** legs, m = 17.09; was 16.68 with eight) | this single contrast (one-sided .0304, power .8, m = 7.38) |
|---|---|---|
| .05 | 18 | 8 |
| .1 | 71 | 30 |
| .2 | 282 | 119 |
| .3 | 634 | 266 |

Which legs a first campaign carries is for C and D to fix before the pilot. D's warning: the only paired c1d figure on record is an SD of .143 in raw accuracy, reader against reader. On the
plan's score that is about .29, or **roughly 850 seeds** by the nine-leg formula with the 1.2 bound (about 360 for one
leg alone). It is a different contrast, so a warning, not a forecast. Luan hears it before the pilot is paid for.

**R1.3's checks, found on main 8480739d5.**

| Check | Test |
|---|---|
| R-FORK-ISOLATION | `test_taught_problems_home::test_a_posed_reader_reads_a_reset_fork_and_never_drives_the_live_reservoir` (planted: a read on the live pool moves it) |
| R-WIDTH-FOLLOWS-N | `test_g9_recut_run::test_one_join_on_a_pool_whose_posed_learners_are_all_solved_refuses_by_name`, `::test_run_row_refuses_a_join_at_sleep` (planted: one join) |
| R-REBUILD-RECORD | `test_g9_recut_run::test_a_fresh_pool_never_passes_the_pool_check` (a pool with no record is void), `::test_run_row_voids_a_fresh_pool_that_differs_from_the_saved_one`. Gap: no test deletes a saved record and then runs the whole row |
| R-ONE-POOL, R-FORK-IS-COPY | `test_g9_posed_actor.py` lines 103-147 |

**Needs a measurement first:** whether c1d is solved without growth (4), R1.21's conditions 3 and 4 (2), campaign size (11), BETA (3, two problems only), N for a campaign (13). The dev block is
the first measurement, the pilot the second.

**Order.** Batches 5, 4 and 6 (PR 169) land -> the growth confirmation runs and passes -> sizes filled in -> the patch (N0, reds, fixed-schedule switch) lands with its own review and battery
-> S1-S10 signed -> keeper claims the seeds -> fixture check
(S2) on the landed tree (for the screen: its frozen tree, S2's line of 2027-01-02) -> screen (uncounted) -> freeze -> R1.3 checks green -> pilot (spends no alpha) -> campaign
size, Luan if above 69 -> campaign, the first run that spends alpha.

**Cost.** On fixture seeds one teach cost 0.22 CPU seconds with 9 units and 0.97 with growth up to 135, on a busy 4-core
cloud machine. So an unsolved c1d arm costs roughly 0.8 to 3.4 hours of one core under S4 (b), and 12 to 52 under
(a). **r6: no arm stops early any more, so every arm costs the full 16 attempts.**
The confirmation's rehearsal is the better guide: 32 to 40 minutes an arm, 42 to 57 for all units at the start (its section 9).
That is about 2.3 to 3 core-hours a seed for the four arms.

## 3. Text to sign

Each line stands alone: CONFIRM, CHALLENGE, or CONFIRM WITH CHANGES.

- **S1.** Growth in A0, A5, A10 and A10T uses PR 169's law: feed `join_law_ordinal.v3` and source `column.v1`; A0, A10 and A10T also restart
  (`start_weights.v1`). N0 is A0's pose with zero feed columns and no feed law. It runs in two forms, **without restart and with it** (Q2). The zero columns of r1-r3 stay withdrawn
  for every other arm. No seed runs before PR 169 is on main and the confirmation's verdict is PASS, and the stop rule under HOLD does not apply.
- **S2.** For G9 on scratch homes only, the posed reader is `event.v1/raw`, taught by `reader_teach = label_margin_v1` with
  `m_r = reader_d1(...)` of that reader (its own D1), `reader_band = {ratchet_v1, w_max = canonical_out_w_max(9 labels,
  seed)}` and `teach_cap` per S4. This is **label teaching, no longer reward teaching**, so no G9 sentence may credit
  reward learning for the posed answers. `diagnosis=False` stays. It is not a live adoption and sets nothing for other
  rows. R1.21's four conditions, by name:
  1. A named adoption line: **waived** for this read. S2 names the reader for scratch G9 only; P9e stage 1 and P5b stay open.
  2. Re-pin of R1.1-R1.20: **met in words**. R1.4: 256 lines, no joins, width unchanged. R1.17-R1.19: no recurrence leg is
     read. R1.18: no widening is used. All others unchanged.
  3. The c1d eligibility screen rerun under this reader: **not met yet**. If Q3 moves need to M1, S5 screens M1 instead and C and D rule
     whether that meets this condition. **C and D: it does, for this read only; the c1d screen stays owed for anything that rests on c1d.**
  4. The drive-share diagnostic: **not met yet**; run beside S5 as the drive share of the top lines. Its rank half
     ("outside the last 32 ranks") has no meaning for a reader without ranks and is waived.

  Before any dev seed, on the landed tree, with this reader, rule, cap, feed law and fixed schedule: one pose each of A0, both N0 forms and A5 on
  fixture seed **9901 at 1 epoch per attempt**, plus one A0 pose at the real **25 epochs** per attempt (D). Each must run all 16 attempts.
  On c1d, not M1, so M1 stays unseen by G9 until the screen.
  - **2027-01-02, signed by D (14:42Z, 14:47Z) and C (14:52Z), with their changes in it:** "The screen alone may run on its own frozen tree instead of the landed tree:
    commit 84201da55c8505179b6cf964d337c3e157886ec4 of branch `claude/g9-screen-tree-0102` for the code, with only text and then the filled-in blanks after it. It is
    batch 36's joined head 9e88f0003 and on it PR 239's head 83be78c9f (it holds PRs 221 and 230). 'On the landed tree' above and in the Order line reads, for the
    screen only, 'on that frozen tree'. Once these pull requests are on main, the screen's files are compared. If any differs, seed 9900's fixture and this check run
    again there before the pilot takes a size from the screen, and the fixture must give the same numbers on main. Seed 9900's four arms at 25 epochs (c1d) are also made
    on both trees by the driver, and compared whole as `_timeless` rows, answers and drive lines included. Same numbers: every value that both trees' rows hold is equal;
    a field that only main has is no difference. If they aren't the same, the screen's result speaks of its own tree only. The pilot and the campaign stay on a landed tree."
- **S3.** The first read uses one problem, the one Q3 settles. **A0 against N0 asks whether growth is needed.** A0 against A5 is reported only (Q1).
  **On M1, need is nearly the confirmation's own contrast again**: same problem, units, feed, restart and teaching length. New are the fixed schedule, the problem alone on its
  brain, the .25 margin, the N0 without restart and the silencing check.
  BETA stays unset and is not needed (Q4). Retention across problems, G-R9 (v), transport, the return path, and growth only on failure are NOT READ.
  **This staged read cannot return MET, so T117 stays open.**
- **S4.** **Fixed schedule: every arm runs all 16 attempts and is scored once, at the end.** The solved check is recorded at every attempt and
  stops nothing, until a check has passed its own test and C and D sign its use. Every arm except A5 attempts once before any growth;
  A5 holds its units from the start. B = 12,800 teaches: 16 attempts (1, then 5 in each of 3 budgets; `k_max` 3) x 25 epochs x 32 teaches,
  with `teach_cap` 12,800. B equals the cap exactly.
  - Attempts are shorter than G3's 400 epochs, so G9 and G3 attempts are not comparable.
  - Not taken: raising the cap to 192,000 for scratch G9 (about 15 times the compute on every arm).
  - A row with fewer than 16 attempts, or an A0, A5 or N0-with-restart row without exactly 135 units, is VOID. (N0 with restart: fewer units mean
    fewer restarts.)
  - **DATED 2026-12-23, S4b, signed by D (at ad6409b01) and by C (at 2ea91cd93) on 2026-12-23:** the 135-unit rule holds for **every** arm, N0 without restart
    included. A row of any arm with fewer than 16 attempts, or without exactly 135 units, is VOID. Why: both N0 forms are A0's pose with zero
    feed, so an N0 row that holds fewer units is a broken run, not a weaker control. The build already refuses it (`G9_UNITS_SHORT`). Nothing else in S4 changes.
- **S5.** The screen: the same 8 exposed seeds for each arm, uncounted, never reused. "Solves" means **every held-out `future` item right after
  attempt 16**. **Both N0 forms and A0 gate; A5 is reported only.** In order:
  1. **N0.** If either form solves 3 or more of 8, this problem cannot test need, and the pilot does not start.
  2. **A0.** It must solve at least 6 of 8, or stop: "engine floor on dev seeds". The bar is fixed
     now and is not set again after the confirmation (C and D). It is strict: a good engine passes it 80% of the time at a true rate of .8, 55% at .7 and 32% at .6.
     Silencing its units must lower the right count on at least one
     solved seed, or "growth did not reach the answers", stop. That shows reach, not benefit.
  - **GO** = both N0 forms at most 2, and A0 at least 6 with reach. No stop is a null result about growth.
  - **Chance of GO for a good engine** (A0 at a true .8), because N0 must also stay under its line. A disclosure, not a forecast; arms taken as independent, so two
    N0 forms that mostly agree land between the columns:

    | each N0's true rate | one N0 form | both forms, as here |
    |---|---|---|
    | .04 (M1 without units: 3 of 80 in the offline fit, 8 exposed seeds x 10 text orders) | 79% | 79% |
    | .125 | 74% | 69% |
    | .25 (the planning rate) | 54% | 37% |

  - **Every N0 row** is read with its units present and silenced; one different answer voids it. A void row is reported as void, never counted as
    "N0 failed"; with fewer than 8 valid rows in either N0 form, or fewer than 8 valid A0 rows, the screen goes back to C and D.
  - **Reported for every seed and arm:** the check's result at each attempt, whether the held-out items were right after the first
    attempt and after the last, and the units held. "Right at first, wrong at the end" on A0 is named as **harm by growth**, with its count.
  - After the first attempt, A0 and both N0 forms must agree on every answer, since nothing has differed yet. A difference is a fault and voids those rows.
- **S6.** The values of `g9-item4-values-DRAFT-1217.md` r8 (V1-V6), including the C-COST metric, are confirmed. D confirmed this line on r2; since
  then epochs (25), B, `t_post_g` (15), the feed law, the source, restart and the return rows (Q5) have changed.
- **S7.** Only after S5's GO. The pilot is 17 seeds of both N0 forms, A0 and A5 at N = 256, plus one seed each of A10 and A10T as an instrument check. It
  measures the two solve rates and the A0-A5 SD. **Planning rates (C and D):**
  - **N0 is planned at .25 until the pilot**, not at the confirmation's rate, because that arm restarts. The pilot's own N0 arm then resets it, up or down, at its one-sided 80%
    upper limit (0 of 17 gives .09, 1 gives .17, 2 gives .24, 3 gives .30). With two N0 forms, each gets its own limit and the larger sets the size (C and D).
  - **A0 is planned at the one-sided 80% lower limit of the confirmation's rate** (67 of 84 gives .75, 59 gives .65), since a rate that had to pass is flattering. The pilot may lower it, to
    the 80% upper limit of its own A0 rate when that is below the plan. It never raises it.
  - **No campaign if planned A0 minus reset N0 is .25 or less after the pilot.** It goes back to C and D, margin unchanged. The record says "gap not shown at 17 seeds", not
    that growth failed. At true rates of .8 and .25 this happens by chance about 15% of the time with one N0, and up to 27% with two.
  - **No campaign if A0's planned rate is .5 or less after the pilot.**
  - **The size also covers A0's own solve bar, and the largest requirement sets it.** Seeds for that bar alone (above .5, one-sided .0304):

    | A0's planned rate | at .8 power | at nine-leg power |
    |---|---|---|
    | .80 | 20 | 37 |
    | .75 | 30 | 55 |
    | .70 | 46 | 89 |
    | .65 | 82 | 161 |
    | .60 | 187 | 367 |

  - **The size is fixed before any campaign seed.** So it may go up or down after the pilot, never after the campaign starts.

  It spends no alpha and makes no claim. R1.3's
  checks are green before it. The size follows the need margin (.25), both need contrasts, and, for the mean-score legs, R1.11's delta .05, and goes to Luan with its cost if above 69.
- **S8.** Section 7 guard: option (b), a dated waiver. The claim sentence says decision 2 is not covered.
- **S9.** Sizes for the keeper, **not to be claimed while the hold stands**: 8 dev seeds (9080-9087 proposed) and 17 pilot seeds (9456-9472, or 9120-9136
  directly if the 9420 reservation stands). No campaign block is asked for now.
  - **2026-12-24, signed by D (00:46Z) and C (01:12Z):** "2026-12-24: the proposed seeds 9080-9087, 9456-9472 and 9120-9136 are replaced by seeds of 672000-735999 from the clean list, every 64th number. Sizes 8 and 17 stay. Nothing is claimed while the hold stands. If the keeper refuses the block, S9 names no seeds." The clean list is in `g9-seed-block-PROPOSAL-1224.md`.

- **S10.** The contrasts and what each may say:

  | Contrast | If it passes, the result says | It may not say |
  |---|---|---|
  | **Need: A0 > N0 without restart, and A0 > N0 with restart** (main; both must pass) | "Within this teaching budget the brain solved this problem on x of n seeds without extra units, and on y of n with them", where y is A0 and x is the **better** of the two N0 forms, and that each gap is above 25 points. The word **"needed"** only if both N0 upper bounds are also below .5 and silencing A0's grown units lowers its score | that growth was gradual, well aimed or used only when needed; that gradual or targeted growth is better; that nothing else would have worked |
  | **Timing: A0 against A5** (reported only, Q1) | the interval | "tie", or "gradual growth is better", whatever the numbers: with restart, a lead can only mean that A5's longer training hurt it, or luck of the lesson order |

  Not said by either contrast: that the engine grows only on failure (section 1d, 1), that its solved check works, that the return path helps, or that
  learned units beat random ones (the confirmation's claim, cited).

  Growth stays **uncredited** if: either N0 form solves as well as A0, even if A0 beats A5; A0 misses its own solve bar; A0 beats N0 but
  silencing its units does not lower the score; or N0 stopped before its full budget. If both need contrasts pass, extra units were needed, and growing them
  gradually still earns no credit. An underpowered contrast is inconclusive, not a null. Even
  a full pass credits no **targeted** growth: that needs A2 and A6, both unbuilt. Choosing among existing neurons first is
  G10's claim, not G9's.

  "N0's upper bound" is the one-sided bound at the leg's own .0304. At a true rate of .25 it falls below .5 with chance 91% at
  39 seeds (13 or fewer solved) and 99% at 70 (26 or fewer), so "needed" is a little harder to earn than the leg itself.

  Campaign order: G-a, L1 A0 > A9, **L2 need**, A6, A1, A2, A4, A8-imp, transport. Timing leaves the tested legs (Q1),
  but need is now two contrasts that must both pass, so **nine legs remain** and the strictest-leg figure stays m = 17.09. The need size at full-campaign power stays 70. A5 runs on every seed
  in any case, and while that contrast is only reported neither a win nor a tie is read from it. This closes r5's open point.

Signed: C 2026-12-23, D 2026-12-23 (S1 to S10 at 1bc6f2f08). Any change to S1-S10 goes back to both.

## 3b. Plan text agreed by A and B (in the plan by PR 173, not on main yet; not the owner's words)

For row G9 and G-R9 (i). **A and B have both agreed to this text (2026-12-23).** It enters the plan by its own dated change, not by this file:

> G-R9 (i) is read as two contrasts. **(i-a) Need, the main contrast:** the engine solves the registered problem on more
> seeds than each of two N0 arms does, by more than the registered margin. Both are the same loop, teaching budget and seeds, with grown
> units unable to reach the reader; in one the reader never restarts, in the other it restarts as the engine's does. The result is stated as counts: without extra units on x of n seeds (the better N0 arm), with them on y of n.
> It may say "needed" only if the upper bound on each N0 arm's solve rate is below .5. Need is credited only if silencing the grown
> units lowers the score. **(i-b) Timing:** the engine against its presized twin A5 on the same problem and seeds. While growth restarts the
> reader, (i-b) is reported only: the two arms end with the same units and the engine's reader has only its last attempt, so a lead would not show a benefit of
> gradual growth. It becomes a tested leg again, last in the order, when a growth law keeps the reader's learning. A5 runs on every seed. While it is
> reported only, neither a win nor a tie is read from it. Every arm except A5 attempts once before any growth.
> Every arm runs the full schedule and is scored once at its end, until a solved check has passed its own test; until then G9
> does not claim that the engine grows only on failure. That claim stays owed; it needs a solved check that has passed its own test. G9 makes no claim about choosing among existing neurons; that is G10's composition rung.

**Answered by Luan (2026-12-23 15:23Z, verbatim: "The open question: no"):** (i-b) need not pass for the engine to count as done; the coordinator read the
answer as "No, needing growth is enough". (i-b) still runs and is reported. Section 1d, point 3 bears on it: with restart, (i-b) can hardly pass. Luan was given two
cautions with the question: this makes "engine done" easier to reach, and it was proposed after two exposed fixture seeds showed A5 matching A0. No counted seed has been read.

## 4. Where I am least sure

- **Which check S4 records (C's naming point).** S1 sets no `check`, so it is the engine's validation check, right on all 8 validation items. C suggested `four_refits.v1`
  and signs with or without it. Not taken, because no pass ends a run here: each passed validation would then cost four more fits, about three times that attempt's own teaching.
  The stricter check's own test is the owed row above, in the G3 growth thread.

- **Point 3 of section 1d is an argument from the code, not a run.** The confirmation's report-only arm "all 135 units from the start" records its first
  attempt, so it will show how close the two really are.
- **Two gating N0 forms (Q2) make the screen harder for a good engine:** GO falls from 54% toward 37% at the planning rates. C and D have seen this and
  kept 2 of 8 for each form.
- The bar of 3 of 8 and the one-seed silencing bar are judgements, not computed optima.
- **The build (2026-12-23, after the signatures; not reviewed yet).** `g9-build-r9-1223.patch.txt` applies to cee269208 and replaces `g9-need-patch-1223.patch.txt`: the
  fixed-schedule switch, both N0 forms (`N0`, `N0R`) and S1's, S4's and Q5's refusals, all off unless posed. Not in it: G9's registration of M1, and the screen driver that reads the
  held-out items after the first attempt and checks that A0 and both N0 forms agree there.
- Pipeline check of the build, not a score: c1d, exposed seed 9900, 1 epoch per attempt (`g9-build-r9-four-arms-1223.py.txt`). A0, N0, N0R and A5 each ran 16 attempts, 512 teaches and 135 units, with no
  return signal and no void; both N0 forms read the same with units silenced.
- **The build is PR 175**, on batch 6. C and D confirmed it and the driver at 2ea91cd93; the patch files here are the reviewed record. PR 175 adds C's folds (`g9-c-folds-1223.patch.txt`):
  `sc012b` refuses a void row that kept its reads, and six tests. Two notes from C: "right at first, wrong at the end" can count one slip in 48 answers as harm; and
  **the commit that lifts HOLD names the one `--out` folder**, because "a seed is read once" holds per folder. That commit goes back to C and D.
- **D's changes to the build (2026-12-23), folded.** Off the fixture seeds an arm now refuses any growth setting S1 doesn't sign: `G9_FEED_LAW` (a law other than
  `join_law_ordinal.v3`; the N0 arms carry none) and `G9_GROWTH_FIX` (a source other than `column.v1`, no source, or a named `check`), N0 and N0R included. `fixed_schedule` is on the P3 line.
  The four-arm script posed N0 and N0R with the random source; the driver poses them with `column.v1`, as S1 says, and replaces that script.
- **The screen driver** (`instruments/g9_screen.py`, in the patch). Locked: every seed but fixture seed 9900 on c1d is refused while `HOLD` is set; the problem and the seeds are blank too.
  A short run is kept as a void row by name, and a seed whose file exists is refused, also after a crash. Each arm's row is saved as it finishes; an arm the driver
  never finished (`G9_ARM_LOST`), a failed end read (`G9_FRESH_READ_FAILED`) and an A0 row whose silenced read was refused (`G9_SILENCED_READ_REFUSED`) are void by name
  (D's two changes at ad6409b01; only that difference: `g9-screen-driver-d-changes-1223.patch.txt`). If A0's row is void, A5 has no size and is void too (`G9_A5_UNSIZED`).
  The read after the first attempt asks each of the 12 held-out texts once; the end read asks the same 12 in 4 passes (48 answers). "Right" means all of them in both.
- Rehearsal of the driver, not a score: c1d, seed 9900, 1 epoch per attempt (`g9-screen-rehearsal-9900-1223.jsonl`). Four valid rows, 16 attempts and 135 units each; A0, N0 and N0R gave the
  same 12 answers after the first attempt. A second run on the final code gave the same answers. Held-out at the end: N0 36, N0R 32, A0 48 and A5 48 of 48; with units silenced N0 36, N0R 32, A0 12, A5 24.
- Section 1b's rows used the old order (grow, then attempt). They are not evidence about the new one.
- N0's short-budget check is now planted one attempt short (60 of 64 teaches), with the full budget as its passing control.
