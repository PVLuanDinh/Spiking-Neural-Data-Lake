# G9 first counted run: open items and the text to sign (2026-12-23, DRAFT, pre-data, UNCERTIFIED)

No seed is claimed, drawn or read here, and nothing in this file starts a run. Nothing is ruled until signed. The registered text stays
`g9-campaign-prereg-DRAFT.md` (RC, "the plan text" below); values are in `g9-item4-values-DRAFT-1217.md` r4.
Code base: main 8480739d5. "Batch 3" = PR 158, "batch 4" holds PR 102; neither is on main today.

**Who signs.** RC names reviewers C and D for G9; this request names A and B. Either A and B sign as G9's reviewers
by a dated line (S0), or C and D sign too. Items marked Luan are not a reviewer's to settle.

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

## 2. Every open item

"Measure" = needs a measurement before the value can be fixed.

| # | Item | What sets it | Proposed value and basis | Signs | Waits for | Measure? |
|---|---|---|---|---|---|---|
| 1 | Feed columns | V4; F5 design | `join_law_ordinal.v1` for A0, A5, A10, A10T (section 1) | A+B | batch 4 on main | no |
| 2 | Reader | R1.21, which holds the freeze until a dated adoption line | `event.v1/raw` (E.S1), G9 scratch homes only. It solved c1d without growth on 80 of 320 seeds, the incumbent on 0 of 320 (PR 46; fixture pools; no live licence). Under the incumbent an all-fail floor is a real risk | A+B, with the T131 owner | batch 3 on main; T131 part B, or its 2026-12-31 fallback date | the dev block tests it |
| 3 | BETA | amendment (h): G2's repaired stack, the O1 contest, a retention read, a multi-problem arm port. Never set by hand | **none; not needed.** One problem (item 4). It cannot be read as written: G2's repair was parked Dec 22, so (h) needs its own amendment before a two-problem run | A+B (the scope line) | nothing for one problem | yes, for two problems only |
| 4 | Problems | V1 | c1d alone. After a c1d solve that grew units, a second problem refuses `BETA_UNSET`. Retention across problems and G-R9 (v) are then NOT READ | A+B | item 3's scope line | no |
| 5 | Budget B | R1.11: max of (a) and (b) | B = B(a) = 15 attempts x 400 epochs = 192,000 exchanges. The loop stops at 3 budgets, so a larger B(b) adds only idle time. Changes R1.11 by a dated amendment | A+B | nothing | no; the dev block reads cost |
| 6 | Dev block | R1.11 | 8 seeds, A0 then A5, go rule S5 | A+B | items 1, 2, 5, 9 and the seed line | it is the first measurement |
| 7 | Test values V1-V4 | values draft r4 | epochs 400, `t_post_g` 13.0, k 8, batch 9 (G3's frozen values); return weight 0.2 (a fixture value, author's choice); `sleep_ticks` 10 (the G10 driver's default) | A+B | item 1's correction (done in r4) | no |
| 8 | C-COST metric | V5 | mean ln(CPU A5 / CPU A0); favours A0 only if the 90% interval lies above ln 1.10 | A+B | nothing | no |
| 9 | Arms in the first read | RC 4.1 asks for every arm; 5 are built | staged: A0, A5, A10, A10T on c1d. A7 stays NOT READ (R1.20). The 16 unbuilt arms make no claim. A10's posed contrast is a structural null | A+B | nothing | no |
| 10 | Pilot size | the SD-ratio rule | 17 seeds (ratio 1.2); 26 at 1.15, 10 at 1.3 | A+B | the dev block's go | yields the SD |
| 11 | Campaign size | R1.11, delta .05 | **not proposed.** By pilot SD: .05 -> 18, .1 -> 69, .2 -> 275, .3 -> 619. One c1d test item is 1/12 of raw accuracy, so an SD above .1 is likely | A+B; **Luan** if above 69 (R1.11) | the pilot | **yes, the pilot SD** |
| 12 | Seed block | R1.9 C4: inside 9000-9999 | dev 9080-9087 (inside G3's already-exposed dev range), pilot 9456-9472. Campaign: no block until item 11; the carve has no room for 275. Repo search found no use of either range; the keeper checks the board | A+B on size, then the keeper | sizes signed | no |
| 13 | Pool size N | R1.8, R1.11 | 256 for the dev block and pilot, results labelled "N = 256". A campaign at 256 without the widening result is the plan's one owner value | A+B for the pilot; **Luan** for the campaign | the widening result for the campaign | yes, for the campaign |
| 14 | Never-forget guard | section 7 | (b): a dated waiver; the claim says decision 2 is not covered; `G9_SLEEP_MOVED_POSED` stays on | A+B | nothing | no |
| 15 | G-R9 (v) bound | PLAN row G9 | zero loss: each item right at solve is right after. Basis: Luan's never-forget goal. Used only with two or more problems | A+B | item 3 | no |
| 16 | Item 14a, transport | the plan text, section 6 | design (beta) for the campaign; no transport claim in the first read | A+B | nothing | no |
| 17 | i.S0C1 | R1.22 | not used: it gates only reservoir-crediting arms, none built | A+B | nothing | no |
| 18 | c1d needs growth | PR 161's text asks for it to be shown separately | report A0's silenced read and A5 beside every solve. No "growth is needed" claim from this run | A+B | nothing | the dev block informs it |
| 19 | R1.3's planted checks | R1.3: each fires before any campaign seed | build or map to existing tests. Searching main by name finds only R-ONE-POOL; the other three may exist under other names | A+B | a small build by this thread | no |
| 20 | Freeze | plan text, section 6 | freeze commit, selected battery, pinned hashes | A+B | items 1-10, 12-14 | no |

**Needs a measurement first:** campaign size (11), BETA (3, two problems only), N for a campaign (13). The dev block is
the first measurement, the pilot the second.

**Order.** Batch 3 and batch 4 land -> reader line -> S0-S9 signed -> keeper claims the dev seeds -> dev block (uncounted)
-> freeze -> pilot (spends no alpha) -> campaign size, Luan if above 69 -> campaign, the first run that spends alpha.

**Cost, honestly unknown.** One c1d seed that grew ran past 2 hours of one cloud core before it was killed; seeds
without growth took about 9 minutes. Neither covers the full budget. The dev block starts with one seed, and its measured
cost is reported before the other seven.

## 3. Text to sign

Each line stands alone: CONFIRM, CHALLENGE, or CONFIRM WITH CHANGES.

- **S0.** A and B act as G9's reviewers for this read, in place of C and D named in RC.
- **S1.** The feed columns for A0, A5, A10 and A10T follow `join_law_ordinal.v1`. The zero columns of r1-r3 are withdrawn,
  before any data, because they made growth unable to change an answer. No seed runs before `feed_law=` is on main.
- **S2.** For G9 runs on scratch homes only, the reader is `event.v1/raw`. This is not a live adoption and sets nothing for
  other rows. It satisfies R1.21 for this read only.
- **S3.** The first read uses c1d alone. BETA stays unset. Retention across problems, G-R9 (v), transport and
  "growth is needed" are NOT READ, and no sentence in the result may claim them.
- **S4.** Amendment to R1.11: B = B(a) = 6,000 epochs (192,000 exchanges) for c1d. The dev block no longer sets B.
- **S5.** The dev block is 8 seeds, A0 then A5, uncounted, never reused. GO only if (i) A0 solves at least 6 of 8 and
  (ii) silencing A0's grown units lowers its right count on at least one solved seed. If (i) fails, read "engine floor
  on dev seeds" and stop. If (ii) fails, read "growth did not reach the answers" and stop. Neither stop is a null
  result about growth. Chance of passing (i): 80% at a true solve rate of .8, 14% at .5. Leg (ii) has no computed
  power. A0 against A5 is not read on these seeds.
- **S6.** The values of `g9-item4-values-DRAFT-1217.md` r4 (V1-V6), including the C-COST metric, are confirmed.
- **S7.** The pilot is 17 seeds with A0, A5, A10 and A10T at N = 256. It measures the SD, spends no alpha and makes no
  claim. The campaign size follows R1.11 at delta .05, and goes to Luan with its cost if above 69.
- **S8.** Section 7 guard: option (b), a dated waiver. The claim sentence says decision 2 is not covered.
- **S9.** Sizes for the keeper: 8 dev seeds (9080-9087 proposed) and 17 pilot seeds (9456-9472 proposed). No campaign
  block is asked for now.

Signed: A ____ (date) B ____ (date)

## 4. Where I am least sure

- S2 is the largest judgement. A reader that solves c1d with no growth on a quarter of seeds makes A0 against A5
  harder to separate; a reader that solves none may give a floor. The alternative is to wait for T131's ruling.
- S5 (ii) at one seed is a weak bar, chosen only to catch a path that does nothing.
- 17 pilot seeds rest on accepting a 1.2 ratio between the upper bound and the measured SD.
