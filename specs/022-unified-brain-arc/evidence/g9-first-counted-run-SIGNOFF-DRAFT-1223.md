# G9 first counted run: open items and the text to sign (2026-12-23, r3, DRAFT, pre-data, UNCERTIFIED)

Not a pre-registration: this file registers no run and no seed. What it proposes takes effect only by a dated line in
`g9-campaign-prereg-DRAFT.md` (RC, "the plan text" below), after C and D sign. No dev or counted seed is claimed, drawn or
read here. Values are in `g9-item4-values-DRAFT-1217.md` r5. Code base: main 8480739d5. "Batch 3" = PR 158, "batch 4"
holds PR 102; neither is on main today.

**Who signs.** Reviewers C and D, as RC names them (S0 of r1 is dropped). Items marked Luan are not a reviewer's to
settle. r2 folds D's rulings on r1 (d32a2eb5a), the T131 owner's three additions, and a fixture check (section 1b).
r3 folds D's rulings on r2 (b07180943); one point, `k_max`, is answered instead of folded (S4).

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

The fix is prepared as `g9-feed-law-guard-1223.patch.txt`: `G9Arm` refuses a pose on any non-fixture seed without a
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

## 2. Every open item

"Measure" = needs a measurement before the value can be fixed.

| # | Item | What sets it | Proposed value and basis | Signs | Waits for | Measure? |
|---|---|---|---|---|---|---|
| 1 | Feed columns | V4; F5 design | `join_law_ordinal.v1` for A0, A5, A10, A10T (section 1) | C+D | batch 4 on main | no |
| 2 | Reader and teaching rule | R1.21 and its four conditions | `event.v1/raw` taught by `label_margin_v1` (S2). Labels, not reward: by reward this reader locked on one answer (GAP-1215.md). The 80 of 320 solves were label-taught | C+D; the T131 owner agrees to the reader | batch 3 on main | yes: conditions 3 and 4 |
| 3 | BETA | amendment (h): G2's repaired stack, the O1 contest, a retention read, a multi-problem arm port. Never set by hand | **none; not needed.** One problem (item 4). It cannot be read as written: G2's repair was parked Dec 22, so (h) needs its own amendment before a two-problem run | C+D (the scope line) | nothing for one problem | yes, for two problems only |
| 4 | Problem | V1; RC: A0 against A5 only where A5 fails | c1d, kept only if the no-growth arm N0 fails it (S5). No replacement: D found no better candidate in the problems already read without growth | C+D | the screen | **yes, the screen** |
| 5 | Budget B and the teach cap | R1.11; `teach_cap_for` | 15 attempts x 26 epochs = 12,480 teaches, inside the 12,800 cap (S4, option b) | C+D; A+B own the cap if option (a) is chosen | nothing for (b); a code change for (a) | the screen reports epochs to solve |
| 6 | Dev block, now the screen | R1.11, R1.21 condition 3 | 8 exposed seeds, N0 then A0 then A5, rule S5 | C+D | items 1, 2, 5, 7 and the seed line | it is the first measurement |
| 7 | Test values V1-V4 | values draft r5 | `t_post_g` 13.0, k 8, batch 9 (G3's frozen values); `sleep_ticks` 10 (the G10 driver's default). **Return weight 0.2: the author's choice, no measured basis, frozen before the screen** | C+D | nothing | no |
| 8 | C-COST metric | V5 | mean ln(CPU A5 / CPU A0); favours A0 only if the 90% interval lies above ln 1.10 | C+D | nothing | no |
| 9 | Arms in the first read | RC 4.1 asks for every arm; 5 are built, N0 is prepared | screen: N0, A0, A5. Pilot: A0 and A5, with one seed each of A10 and A10T as an instrument check. No claim for any other arm | C+D | the N0 patch | no |
| 10 | Pilot size | the SD-ratio rule | 17 seeds (80% upper bound at most 1.2 x the measured SD); 26 at 1.15, 10 at 1.3 | C+D | the screen's go | yields the SD |
| 11 | Campaign size | R1.11, delta .05 | **not proposed**; see the size table below | C+D; **Luan** if above 69 (R1.11) | the pilot | **yes, the pilot SD** |
| 12 | Seed block | R1.9 C4: inside 9000-9999 | screen 9080-9087 (inside G3's already-exposed dev range); pilot 9456-9472, or **9120-9136 directly** if the board's 9420-and-above reservation (AGN retest) stands. A repo search (main, batch 3, PRs 17, 46, 102, 161) found no use of any of the three. No campaign block yet | C+D on size, then the keeper | sizes signed | no |
| 13 | Pool size N | R1.8, R1.11 | 256 for the dev block and pilot, results labelled "N = 256". A campaign at 256 without the widening result is the plan's one owner value | C+D for the pilot; **Luan** for the campaign | the widening result for the campaign | yes, for the campaign |
| 14 | Never-forget guard | section 7 | (b): a dated waiver; the claim says decision 2 is not covered; `G9_SLEEP_MOVED_POSED` stays on | C+D | nothing | no |
| 15 | G-R9 (v) bound | PLAN row G9 | zero loss: each item right at solve is right after. Basis: Luan's never-forget goal. Used only with two or more problems | C+D | item 3 | no |
| 16 | Item 14a, transport | the plan text, section 6 | design (beta) for the campaign; no transport claim in the first read | C+D | nothing | no |
| 17 | i.S0C1 | R1.22 | not used: it gates only reservoir-crediting arms, none built | C+D | nothing | no |
| 18 | c1d needs growth | PR 161's text asks for it to be shown separately | not shown; section 1b points against it. No "growth is needed" claim | C+D | the screen | yes, the screen |
| 19 | R1.3's planted checks, due **before the pilot** | R1.3; D's ruling | all present under other names, none to build (table below) | C+D | nothing | no |
| 20 | Freeze | plan text, section 6 | freeze commit, selected battery, pinned hashes | C+D | items 1-10, 12-14 | no |

**Size table for item 11.** The SD here is the **80% upper bound**, not the pilot SD; at 17 seeds the bound is about 1.2
times the pilot SD, so 69 is passed at a pilot SD of about .083.

| SD upper bound | full design (strictest of 8 legs, m = 16.68) | this single contrast (one-sided .0304, power .8, m = 7.38) |
|---|---|---|
| .05 | 18 | 8 |
| .1 | 69 | 30 |
| .2 | 275 | 119 |
| .3 | 619 | 266 |

The single-contrast column applies only if the campaign is registered as that one contrast; C and D fix which before the
pilot. D's warning: the only paired c1d figure on record is an SD of .143 in raw accuracy, reader against reader. On the
plan's score that is about .29, or **roughly 800 seeds** by the full design's formula with the 1.2 bound (about 360 for the
single contrast). It is a different contrast, so a warning, not a forecast. Luan hears it before the pilot is paid for.

**R1.3's checks, found on main 8480739d5.**

| Check | Test |
|---|---|
| R-FORK-ISOLATION | `test_taught_problems_home::test_a_posed_reader_reads_a_reset_fork_and_never_drives_the_live_reservoir` (planted: a read on the live pool moves it) |
| R-WIDTH-FOLLOWS-N | `test_g9_recut_run::test_one_join_on_a_pool_whose_posed_learners_are_all_solved_refuses_by_name`, `::test_run_row_refuses_a_join_at_sleep` (planted: one join) |
| R-REBUILD-RECORD | `test_g9_recut_run::test_a_fresh_pool_never_passes_the_pool_check` (a pool with no record is void), `::test_run_row_voids_a_fresh_pool_that_differs_from_the_saved_one`. Gap: no test deletes a saved record and then runs the whole row |
| R-ONE-POOL, R-FORK-IS-COPY | `test_g9_posed_actor.py` lines 103-147 |

**Needs a measurement first:** whether c1d is solved without growth (4, 18), R1.21's conditions 3 and 4 (2), campaign size (11), BETA (3, two problems only), N for a campaign (13). The dev block is
the first measurement, the pilot the second.

**Order.** Batches 3, 5 and 4 land -> the guard patch lands -> S1-S9 signed -> keeper claims the seeds -> fixture check
(S2) on the landed tree -> screen (uncounted) -> freeze -> R1.3 checks green -> pilot (spends no alpha) -> campaign
size, Luan if above 69 -> campaign, the first run that spends alpha.

**Cost.** On fixture seeds one teach cost 0.22 CPU seconds with 9 units and 0.97 with growth up to 135, on a busy 4-core
cloud machine. So an unsolved c1d arm costs roughly 0.8 to 3.4 hours of one core under S4 (b), and 12 to 52 under
(a). Solved arms stop early; the fixture ones took 0.3 to 3 minutes.

## 3. Text to sign

Each line stands alone: CONFIRM, CHALLENGE, or CONFIRM WITH CHANGES.

- **S1.** The feed columns for A0, A5, A10 and A10T follow `join_law_ordinal.v1`. The zero columns of r1-r3 are withdrawn,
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

  Before any dev seed, on the landed tree: one c1d pose of A0 on fixture seed 9900 with this reader, rule, cap and feed law,
  past the second attempt, and one of N0. Section 1b did both on a scratch merge.
- **S3.** The first read uses c1d alone, and only if S5 keeps it. **A0 against A5 tests when units arrive, not whether they
  are needed**: A5 holds the same units from the start. BETA stays unset. Retention across problems, G-R9 (v),
  transport and "growth is needed" are NOT READ. **This staged read cannot return MET, so T117 stays open.**
- **S4.** B = 12,480 teaches for c1d, the lifetime total: 3 budgets (`k_max` 3, unchanged) x 5 attempts x 26 epochs x 32
  teaches, with `teach_cap` 12,800. **All three budgets together stay under the cap**; one budget is 4,160.
  - D confirmed this option and asked to name `k_max = 1`, "because a second budget would pass the cap". That holds if one
    budget is 12,480. Here 12,480 is already all three. At `k_max = 1` B falls to 5 attempts, 4,160 teaches and at most
    45 units, and it needs a code change (`taught_values` takes no argument). So r3 keeps `k_max` 3 and asks D to
    confirm or overrule.
  - Attempts are shorter than G3's 400 epochs, so G9 and G3 attempts are not comparable. The fixture solves needed 64 to
    192 teaches at 1 epoch per attempt.
  - Not taken: raising the cap to 192,000 for scratch G9 (the T131 owner's preference). It needs A and B's cap ruling and
    a code change, and costs about 15 times the compute on every unsolved arm.
  - B = B(a) alone, which R1.11 recorded as a losing position. So S5 reports epochs to solve, and it returns to C
  and D if any solve uses more than half of B.
- **S5.** The screen: the same 8 exposed seeds for three arms, uncounted, never reused. "Solves" means **every held-out
  `future` item right**, not the loop's validation stop. Every arm's own solve count is reported. In order, each step
  only if the one before passes:
  1. **N0, no growth effect.** A0's pose with zero feed columns: units are born but cannot reach the reader. If N0 solves
     3 or more of 8, c1d is **dropped**: it does not need growth. Stop.
  2. **A0.** It must solve at least 6 of 8, or "engine floor on dev seeds", stop. Silencing its units must lower the right
     count on at least one solved seed, or "growth did not reach the answers", stop. That shows reach, not benefit.
  3. **A5.** If A5 solves 3 or more of 8, the reading is "extra units help; growing them gradually is not shown to". **The
     pilot stops and the question goes to A and B**, because changing the main contrast is a plan change.
  - **GO** = N0 at most 2, A0 at least 6 with reach, A5 at most 2. No stop is a null result about growth.
  - Chances: at T131's no-growth rate of 25% (80 of 320, its own teaching path, so a guide only), N0 stays at 2 or fewer
    with chance 68%, and A0 would reach 6 by luck with chance 0.4%. A0 reaches 6 with chance 80% at a true rate of .8.
    A5 stays at 2 or fewer with chance 96% / 55% / 14% at a true rate of .1 / .3 / .5.
- **S6.** The values of `g9-item4-values-DRAFT-1217.md` r5 (V1-V6), including the C-COST metric, are confirmed. D
  confirmed this line on r2. The return weight 0.2 is the author's choice, frozen here.
- **S7.** Only after S5's full GO. The pilot is 17 seeds of A0 and A5 at N = 256, plus one seed each of A10
  and A10T as an instrument check. It
  measures the SD, spends no alpha and makes no claim. R1.3's checks are green before it. The campaign size follows
  R1.11 at delta .05 with the multiplier named beforehand (size table), and goes to Luan with its cost if above 69.
- **S8.** Section 7 guard: option (b), a dated waiver. The claim sentence says decision 2 is not covered.
- **S9.** Sizes for the keeper: 8 dev seeds (9080-9087 proposed) and 17 pilot seeds (9456-9472, or 9120-9136
  directly if the 9420 reservation stands). No campaign block is asked for now.

Signed: C ____ (date) D ____ (date)

## 4. Where I am least sure

- **I expect the screen to stop before a GO.** On the two fixture seeds that finished, A5 scored the same as A0. A5 holds
  the same units, so when A0 solves a seed A5 often should too. That would end at step 3, which is a real question for
  A and B: whether G9's main contrast should be growth against no growth (A0 against N0) instead of A0 against A5.
- The bars of 3 of 8 and the one-seed silencing bar are judgements, not computed optima.
- D's one unfolded point is `k_max` (S4).
