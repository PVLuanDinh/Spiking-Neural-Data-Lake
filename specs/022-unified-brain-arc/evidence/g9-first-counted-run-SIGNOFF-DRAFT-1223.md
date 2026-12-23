# G9 first counted run: open items and the text to sign (2026-12-23, r5, ON HOLD, DRAFT, pre-data, UNCERTIFIED)

Not a pre-registration: this file registers no run and no seed. What it proposes takes effect only by a dated line in
`g9-campaign-prereg-DRAFT.md` (RC, "the plan text" below), after C and D sign. No dev or counted seed is claimed, drawn or
read here. Values are in `g9-item4-values-DRAFT-1217.md` r6. Code base: main 8480739d5. "Batch 3" = PR 158, "batch 4"
holds PR 102; neither is on main today.

**Who signs.** Reviewers C and D, as RC names them (S0 of r1 is dropped). Items marked Luan are not a reviewer's to
settle. r2 folds D's rulings on r1 (d32a2eb5a), the T131 owner's three additions, and a fixture check (section 1b).
r3 (17f8c69f2) folded D's second round and D signed it; `k_max` stays 3. **r4 changes the main contrast**, as A and B both
recommend (their answers of 2026-12-23), so r3's signature does not carry over to S3, S4, S5, S7 or S10.
r5 folds A's, B's and D's answers on r4 (7ea00f521). D signed S3 and S4 there and confirmed the .25 margin; r5 changes one
sentence of S4 ("every arm except A5"), so D confirms that line again.

**HOLD, 2026-12-23. This text is not ready to sign and no screen may start.** An offline forecast on exposed fixture seeds
(`g9-offline-need-forecast-1223.md`) says c1d cannot test need as growth stands: N0 is forecast to solve 3 of 8, the stop
line, and A0 0 of 8, against the 6 it needs. Two causes: no grown unit fires on some of c1d's texts and not others, and the join-law feed is too weak to carry units
that do. Reviewer B confirmed the forecast. The hold
lifts when G3's growth fix is ruled, and by a dated line here. B's bar first: an offline pass on the three-way problem, real
grown units solving at least 6 of 8 and no units at most 2. If they change the unit source or
the feed, S1, S4, S5 and the sizes are read again.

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
| `G9_GREW_UNASKED` | a problem is solved at the first attempt and a unit was added |
| `G9_FEED_ZERO`, `G9_N0_FED` | an arm other than N0 has zero feeds; N0 has any feed |
| `G9_N0_SHORT` | N0 is unsolved and stopped before its full teaching budget |
| `G9_N0_UNITS_ANSWER` (row VOID) | any single N0 answer differs with its units present and silenced (answers compared, not counts) |

Each fires on a planted case; the order test also shows today's order (grow, then attempt) with the switch off. Tested on a
scratch merge of main and 085bf9b6b (holds PR 102): the arm file's 24 tests pass, and 166 older tests of the loop, grower,
adapter and row pass. 20 older tests fail there **with and without** the patch (byte-exact and census checks). It applies to that
merge, not to today's main, so it goes in after batch 4 and needs its own review and battery.

## 2. Every open item

"Measure" = needs a measurement before the value can be fixed.

| # | Item | What sets it | Proposed value and basis | Signs | Waits for | Measure? |
|---|---|---|---|---|---|---|
| 1 | Feed columns | V4; F5 design | `join_law_ordinal.v1` for A0, A5, A10, A10T (section 1) | C+D | batch 4 on main | no |
| 2 | Reader and teaching rule | R1.21 and its four conditions | `event.v1/raw` taught by `label_margin_v1` (S2). Labels, not reward: by reward this reader locked on one answer (GAP-1215.md). The 80 of 320 solves were label-taught | C+D; the T131 owner agrees to the reader | batch 3 on main | yes: conditions 3 and 4 |
| 3 | BETA | amendment (h): G2's repaired stack, the O1 contest, a retention read, a multi-problem arm port. Never set by hand | **none; not needed.** One problem (item 4). It cannot be read as written: G2's repair was parked Dec 22, so (h) needs its own amendment before a two-problem run | C+D (the scope line) | nothing for one problem | yes, for two problems only |
| 4 | Problem | V1; the need contrast | **on hold (forecast above).** c1d, for the need question only if N0 fails it (S5). The three-way version is not usable until growth is fixed, and is then the better test (B). If N0 solves it, c1d stays as the problem where the engine must not grow. No replacement found | C+D | the hold, then the screen | **yes, the screen** |
| 5 | Budget B and the teach cap | R1.11; `teach_cap_for` | 16 attempts x 25 epochs x 32 = 12,800 teaches, exactly the cap (S4) | C+D | the patch | the screen reports epochs to solve |
| 6 | Dev block, now the screen | R1.11, R1.21 condition 3 | 8 exposed seeds, N0 and A0 gate, A5 reported, rule S5 | C+D | items 1, 2, 5, 7, the patch and the seed line | it is the first measurement |
| 7 | Test values V1-V4 | values draft r6 | `t_post_g` 13.0, k 8, batch 9 (G3's frozen values); `sleep_ticks` 10 (the G10 driver's default). **Return weight 0.2: the author's choice, no measured basis, frozen before the screen** | C+D | nothing | no |
| 8 | C-COST metric | V5 | mean ln(CPU A5 / CPU A0); favours A0 only if the 90% interval lies above ln 1.10 | C+D | nothing | no |
| 9 | Arms in the first read | RC 4.1 asks for every arm; 5 are built, N0 is prepared | N0, A0 and A5. One seed each of A10 and A10T as an instrument check. No claim for any other arm | C+D | the patch | no |
| 10 | Pilot size | the SD-ratio rule | 17 seeds (80% upper bound at most 1.2 x the measured SD); 26 at 1.15, 10 at 1.3. It also measures the solve rates of N0 and A0 | C+D | the screen's go | yields the SD and the rates |
| 11 | Campaign size | need margin; R1.11's delta .05 for the other legs | **not proposed**; see the size tables below | C+D; **Luan** if above 69 (R1.11) | the pilot | **yes** |
| 12 | Seed block | R1.9 C4: inside 9000-9999 | screen 9080-9087 (inside G3's already-exposed dev range); pilot 9456-9472, or **9120-9136 directly** if the board's 9420-and-above reservation (AGN retest) stands. A repo search (main, batch 3, PRs 17, 46, 102, 161) found no use of any of the three. No campaign block yet | C+D on size, then the keeper | sizes signed | no |
| 13 | Pool size N | R1.8, R1.11 | 256 for the dev block and pilot, results labelled "N = 256". A campaign at 256 without the widening result is the plan's one owner value | C+D for the pilot; **Luan** for the campaign | the widening result for the campaign | yes, for the campaign |
| 14 | Never-forget guard | section 7 | (b): a dated waiver; the claim says decision 2 is not covered; `G9_SLEEP_MOVED_POSED` stays on | C+D | nothing | no |
| 15 | G-R9 (v) bound | PLAN row G9 | zero loss: each item right at solve is right after. Basis: Luan's never-forget goal. Used only with two or more problems | C+D | item 3 | no |
| 16 | Item 14a, transport | the plan text, section 6 | design (beta) for the campaign; no transport claim in the first read | C+D | nothing | no |
| 17 | i.S0C1 | R1.22 | not used: it gates only reservoir-crediting arms, none built | C+D | nothing | no |
| 18 | c1d needs growth | PR 161's text asks for it to be shown separately | this is now the main contrast (S10) | A+B wording, C+D sizes | the campaign | yes |
| 19 | R1.3's planted checks, due **before the pilot** | R1.3; D's ruling | all present under other names, none to build (table below) | C+D | nothing | no |
| 21 | Main contrast | row G9, G-R9 (i) | A0 against N0 (S10). Proposed plan text in section 3b | A+B | their agreement on one text | no |
| 22 | Must growth also **beat A5** for "engine done"? | row G9 today says yes | **open with Luan.** The requirement stays as it is until Luan answers | **Luan** | Luan's answer, before the campaign freezes | no |
| 20 | Freeze | plan text, section 6 | freeze commit, selected battery, pinned hashes | C+D | items 1-10, 12-14 | no |

**Sizes for item 11: the need contrast.** Endpoint: seeds solved, every held-out item right (A). Its margin is its own, not
.05 (B). Paired test on the difference in solve rates, one-sided .0304, error rate held at every split of agreeing seeds;
arms assumed independent within a seed. Script: `g9-need-sizes-1223.py.txt`.

| Margin | A0 / N0 true solve rates | seeds, this leg alone at .8 power | seeds at the nine-leg power .9755 |
|---|---|---|---|
| 0 (any excess) | .80 / .25 | 14 | 23 |
| 0 (any excess) | .80 / .10 | 10 | 14 |
| **.25 (proposed)** | .80 / .25 | **39** | **70** |
| .25 | .80 / .10 | 17 | 30 |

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

**Order.** The hold is lifted -> batches 3, 5 and 4 land -> the patch lands (its own review and battery) -> S1-S10 signed -> keeper claims the seeds -> fixture check
(S2) on the landed tree -> screen (uncounted) -> freeze -> R1.3 checks green -> pilot (spends no alpha) -> campaign
size, Luan if above 69 -> campaign, the first run that spends alpha.

**Cost.** On fixture seeds one teach cost 0.22 CPU seconds with 9 units and 0.97 with growth up to 135, on a busy 4-core
cloud machine. So an unsolved c1d arm costs roughly 0.8 to 3.4 hours of one core under S4 (b), and 12 to 52 under
(a). Solved arms stop early; the fixture ones took 0.3 to 3 minutes.

## 3. Text to sign

Each line stands alone: CONFIRM, CHALLENGE, or CONFIRM WITH CHANGES.

- **S1.** The feed columns for A0, A5, A10 and A10T (not N0) follow `join_law_ordinal.v1`. The zero columns of r1-r3 are withdrawn,
  before any data, because they made growth unable to change an answer. No seed runs before `feed_law=` is on main.
- **S2.** For G9 on scratch homes only, the posed reader is `event.v1/raw`, taught by `reader_teach = label_margin_v1` with
  `m_r = reader_d1(...)` of that reader (its own D1), `reader_band = {ratchet_v1, w_max = canonical_out_w_max(9 labels,
  seed)}` and `teach_cap` per S4. This is **label teaching, no longer reward teaching**, so no G9 sentence may credit
  reward learning for the posed answers. `diagnosis=False` stays. It is not a live adoption and sets nothing for other
  rows. R1.21's four conditions, by name:
  1. A named adoption line: **waived** for this read. S2 names the reader for scratch G9 only; P9e stage 1 and P5b stay open.
  2. Re-pin of R1.1-R1.20: **met in words**. R1.4: 256 lines, no joins, width unchanged. R1.17-R1.19: no recurrence leg is
     read. R1.18: no widening is used. All others unchanged.
  3. The c1d eligibility screen rerun under this reader: **not met yet**; S5 is that rerun.
  4. The drive-share diagnostic: **not met yet**; run beside S5 as the drive share of the top lines. Its rank half
     ("outside the last 32 ranks") has no meaning for a reader without ranks and is waived.

  Before any dev seed, on the landed tree, with this reader, rule, cap and feed law: one c1d pose of A0 and one of N0 on
  fixture seed **9901 at 1 epoch per attempt**, which fails its first attempt and so must grow, plus one A0 pose at the
  real **25 epochs** per attempt (D). Seed 9900 no longer serves: at 25 epochs it stops on its first attempt.
- **S3.** The first read uses c1d alone. **A0 against N0 asks whether growth is needed. A0 against A5 tests when units
  arrive, not whether they are needed**: A5 holds the same units from the start. BETA stays unset. Retention across
  problems, G-R9 (v) and transport are NOT READ. **This staged read cannot return MET, so T117 stays open.**
- **S4.** Every arm **except A5 attempts once before any growth** (section 1c); A5 holds its units from the start. B = 12,800 teaches for c1d, the lifetime total: 16
  attempts (1, then 5 in each of 3 budgets; `k_max` 3, confirmed by D) x 25 epochs x 32 teaches, with `teach_cap` 12,800.
  B equals the cap exactly.
  - Attempts are shorter than G3's 400 epochs, so G9 and G3 attempts are not comparable.
  - Not taken: raising the cap to 192,000 for scratch G9 (about 15 times the compute on every unsolved arm).
  - B = B(a) alone, which R1.11 recorded as a losing position. So S5 reports epochs to solve, and it returns to C and D
    if any solve uses more than half of B.
- **S5.** The screen: the same 8 exposed seeds for three arms, uncounted, never reused. "Solves" means **every held-out
  `future` item right**, not the loop's validation stop. **N0 and A0 gate; A5 is reported only.** In order:
  1. **N0, no growth effect.** If N0 solves 3 or more of 8, c1d cannot test need. It is **kept as the problem where the
     engine must not grow**, and the need pilot does not start.
  2. **A0.** It must solve at least 6 of 8, or stop. If it misses and **any** missed seed stopped with no units, the reading
     is **"growth was not triggered"**: it goes back to C and D and is not called an engine floor. Otherwise it is "engine
     floor on dev seeds". Silencing its units must lower the right
     count on at least one solved seed, or "growth did not reach the answers", stop. That shows reach, not benefit.
  3. **A5.** Its solve count is reported. It stops nothing, and A5 is never dropped because it looks likely to tie.
  - **GO** = N0 at most 2, and A0 at least 6 with reach. No stop is a null result about growth.
  - **Every N0 row** is read with its units present and silenced; one different answer voids it. An unsolved N0 must have
    used its full teaching budget. A void row is
    reported as void, never counted as "N0 failed"; with fewer than 8 valid N0 rows the screen goes back to C and D.
  - **Reported for every seed and arm:** the attempt it stopped on, the units added, and whether it stopped on validation
    with held-out items wrong. The loop stops on validation; the score is held-out, so the two can differ.
  - **If A0 solves with no units,** A5 would have size 0 and its pose refuses (`G9_A5_UNSIZED`). That seed is a tie with
    difference 0, A5 takes A0's row, and it stays in the count (A, D). The same holds in the pilot and the campaign.
  - **Units grown are reported on every seed N0 solves.** On a problem solved at the first attempt the engine adds no unit;
    one added unit is a red.
  - Chances: at T131's no-growth rate of 25% (80 of 320, its own teaching path, so a guide only), N0 stays at 2 or fewer
    with chance 68%, and A0 would reach 6 by luck with chance 0.4%. A0 reaches 6 with chance 80% at a true rate of .8.
- **S6.** The values of `g9-item4-values-DRAFT-1217.md` r6 (V1-V6), including the C-COST metric, are confirmed. D
  confirmed this line on r2; r6 changes only epochs (25) and B. The return weight 0.2 is the author's choice, frozen here.
- **S7.** Only after S5's GO. The pilot is 17 seeds of N0, A0 and A5 at N = 256, plus one seed each of A10
  and A10T as an instrument check. It
  measures the two solve rates and the A0-A5 SD. The planning rates stay .80 for A0 and .25 for N0: **the pilot may raise the
  campaign size, never lower it** (at a true .70 for A0 the need leg alone goes from 39 seeds to 85). It spends no alpha and makes no claim. R1.3's checks are green before it. The campaign size follows
  the need margin (.25 proposed) and, for the mean-score legs, R1.11's delta .05 with nine legs, and goes to Luan with its cost if above 69.
- **S8.** Section 7 guard: option (b), a dated waiver. The claim sentence says decision 2 is not covered.
- **S9.** Sizes for the keeper: 8 dev seeds (9080-9087 proposed) and 17 pilot seeds (9456-9472, or 9120-9136
  directly if the 9420 reservation stands). No campaign block is asked for now.

- **S10.** The contrasts and what each may say:

  | Contrast | If it passes, the result says | It may not say |
  |---|---|---|
  | **Need: A0 > N0** (main) | "Within this teaching budget the brain solved this problem on x of n seeds without extra units, and on y of n with them", and that the gap is above 25 points. The word **"needed"** only if N0's upper bound is also below .5 and silencing A0's grown units lowers its score | that growth was gradual, well aimed or used only when needed; that gradual or targeted growth is better; that nothing else would have worked |
  | **Timing: A0 > A5** (second) | "Adding units after failures beat starting with the same number." | that growth is needed |

  Growth stays **uncredited** if: N0 solves as well as A0, even if A0 beats A5; A0 misses its own solve bar; A0 beats N0 but
  silencing its units does not lower the score; or N0 stopped before its full budget. If A0 beats N0 and ties A5, extra
  units were needed and growing them gradually earns no credit. An underpowered contrast is inconclusive, not a null. Even
  a full pass credits no **targeted** growth: that needs A2 and A6, both unbuilt. Choosing among existing neurons first is
  G10's claim, not G9's.

  "N0's upper bound" is the one-sided bound at the leg's own .0304. At a true rate of .25 it falls below .5 with chance 91% at
  39 seeds (13 or fewer solved) and 99% at 70 (26 or fewer), so "needed" is a little harder to earn than the leg itself.

  Campaign order, nine legs: G-a, L1 A0 > A9, **L2 need**, A6, A1, A2, A4, A8-imp, transport, then **timing last** (A and B
  agree). "Last" means after the last leg **that campaign registers**, so an unbuilt arm cannot block it. Timing is formally
  tested only if need and every leg before it pass; otherwise it is reported only. A5 still runs on every seed and A0 minus A5
  is always reported.

  **Two rules that pull apart, and how this draft reads them.** A: timing is not tested after any earlier failure. B: the tie with
  A5 is read once G-a, A0 > A9 and need have passed, whatever the legs between did. Both hold only if reading a tie is not
  a test. So: after a failure in a middle leg, the interval for A0 minus A5 is reported and can name a **tie**, which costs
  growth its credit, but it can never name a **win**. A and B are asked to confirm that reading.

Signed: C ____ (date) D ____ (date)

## 3b. Plan text proposed to A and B (not in the plan; not the owner's words)

For row G9 and G-R9 (i), B's text with A's tie line, for A and B to agree on or change:

> G-R9 (i) is read as two contrasts. **(i-a) Need, the main contrast:** the engine solves the registered problem on more
> seeds than N0 does, by more than the registered margin. N0 is the same loop, teaching budget and seeds, with its grown
> units unable to reach the reader. The result is stated as counts: without extra units on x of n seeds, with them on y of n.
> It may say "needed" only if the upper bound on N0's solve rate is below .5. Need is credited only if silencing the grown
> units lowers the score. **(i-b) Timing:** the engine beats its presized twin A5 on the same problem and seeds. (i-b) is
> tested last, after the last leg the campaign registers, and only if (i-a) and every leg before it pass; otherwise it is
> reported only. A5 runs on every seed. A tie is read, under the 2026-12-14 tie rule, once G-a, A0 against A9 and (i-a) have
> passed; it leaves (i-b) uncredited and does not undo (i-a). Every arm except A5 attempts once before any growth. On a
> problem solved at that first attempt, the engine must add no units; one added unit is a red, and that seed counts as a
> tie with A5. G9 makes no claim about choosing among existing neurons; that is G10's composition rung.

**Open with Luan:** whether (i-b) must also pass for the engine to count as done. Today's requirement stays until Luan
answers. For the record: this change was proposed after two exposed fixture seeds showed A5 matching A0, no counted seed has
been read, and making need the main contrast makes "engine done" easier to reach only if that requirement is dropped.

## 4. Where I am least sure

- **The hold itself.** The forecast covers eight exposed seeds and matches real runs on three. If it is right, no problem of this
  text form can test need until grown units tell texts apart.
- The need margin of .25, the bar of 3 of 8 and the one-seed silencing bar are judgements, not computed optima.
- Section 1b's rows used the old order (grow, then attempt). They are not evidence about the new one.
- The patch was tested on ii.xor with today's reader, not yet on c1d with the event reader; S2's fixture poses cover that.
- N0's short-budget check is now planted one attempt short (60 of 64 teaches), with the full budget as its passing control.
