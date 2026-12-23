# G9: can c1d, or a three-way version, test whether growth is needed? (2026-12-23, offline forecast)

A forecast, not a counted read, asked for by reviewers A and B before c1d's screen. No brain was taught and no new seed was
drawn: seeds 9900-9907 are the fixture seeds already exposed by G3 and G4 work. The tree is batch 3's head d6ee24f25 (it has
the event reader); the join-law columns of PR 102 were computed by its own rule.

**Result.** c1d would very likely stop at its screen, and A0 would fail it too. The three-way version is not a usable
replacement. The cause is in growth itself: **not one of the units the engine grows tells c1d's texts apart by firing.**

## What was recorded

For each seed, the reader's 256 on/off lines for all 52 texts (32 taught, 8 validation, 12 held-out), with no units, with
A0's own 135 units and law columns, and with 135 hand-planted units that each fire on one (p, q, r1) triple. `future_d` was not
touched. The recorded lines equal the lines behind the engine's own held-out reads on 48 of 48 reads, with units and
silenced, for all 24 recordings.

## Checks (seeds out of 8 with all 12 held-out items right)

| Problem | Units | A: weights exist for every item | B: max-margin fit | B: ridge fit | Reader's own rule |
|---|---|---|---|---|---|
| c1d | none | 8 | 1 | 1 | **3** |
| c1d | A0's 135 | 8 | 2 | 2 | 4 |
| c1d | planted 135 | 8 | 1 | 0 | 2 |
| three-way | none | 8 | 0 | 0 | 0 |
| three-way | A0's 135 | 8 | 0 | 0 | 0 |
| three-way | planted 135 | 8 | 0 | 0 | 0 |
| easy (label = p) | none | 8 | 8 | 8 | 8 |

- "Reader's own rule" is my addition: `label_margin_v1` with its real start weights, item order and band, 25-epoch attempts, up
  to 12,800 teaches, stopping when validation is all right.
- **A's check cannot tell these problems apart.** The 52 texts give 52 independent codes on every seed (exact rank), so some
  weights fit **any** labels at all, at 5.7 times the reader's floor or more within the weight limit. "N0 cannot solve it"
  can therefore not be proved this way for any relabelling of these texts.
- c1d misses are small: usually 11 of 12 held-out items. Three-way scores run from 3 to 11 of 12.

## The screen, forecast arm by arm on c1d

| Seed | 9900 | 9901 | 9902 | 9903 | 9904 | 9905 | 9906 | 9907 | Solved |
|---|---|---|---|---|---|---|---|---|---|
| N0, held-out right of 12 | 9 | **12** | 11 | **12** | 11 | **12** | 11 | 11 | 3 |
| A0, held-out right of 12 | 9 | 11 | 11 | 9 | 11 | 11 | 11 | 11 | 0 |
| A0, units when it stopped | 0 | 90 | 0 | 135 | 135 | 135 | 0 | 63 | |

- **N0 solves 3 of 8, which is the stop line exactly.** A new block could fall on either side.
- **A0 solves 0 of 8** against the 6 it needs. On three seeds it stopped at its first attempt on validation, with held-out items
  wrong and no unit added: reviewer D's "growth was not triggered".
- On the three seeds N0 solves, A0's added units made the held-out score worse.

**Does the forecast deserve trust?** Run in the old order (grow first, one epoch per attempt) it reproduces all seven real rows of
`g9-c1d-fixture-rows-1223.txt` exactly: solved or not, attempts, units and held-out score. Those cover three seeds only.

## Why growth does not help here

- **The units do not discriminate.** On each seed 59 to 75 of the 135 units fire on **every** text and the rest never fire. None
  fires on some texts and not others. What varies is the spike time, by 1 to 4 steps, in 6 to 32 units.
- **The join-law feed is weak for selective units.** The planted units fire on exactly the right triples, about 8 per text, yet
  change under 1 of 256 reader lines per text on average. So better-chosen units alone would not be enough at this feed strength.

## What this says

1. Do not spend the c1d screen yet. It would most likely end at "engine floor", with N0 near its stop line.
2. Do not register the three-way problem: neither A0's units nor ideal planted ones let the reader generalise on it.
3. The blocker is no longer the choice of problem. Growth must first produce units that tell texts apart, and a feed that
   carries them, before any problem of this form can show that growth is needed. That is G3's area, for the reviewers to rule.

## Limits

Units and lines are taken without the return context that teaching reads can carry. Eight exposed seeds, 12 held-out items each. The
three-way units were drawn with three-way labels under c1d's stream names; a registered problem would draw others.

Scripts: `g9-offline-record-1223.py.txt`, `g9-offline-fit-1223.py.txt`, `g9-offline-validate-1223.py.txt` (against the seven real
rows; the recording was repeated at `t_post_g` 15, the fixture's value). Rows: `g9-offline-fit-rows-1223.jsonl`.
