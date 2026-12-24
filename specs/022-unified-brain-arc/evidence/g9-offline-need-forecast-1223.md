# G9: can c1d, or a three-way version, test whether growth is needed? (2026-12-23, offline forecast)

A forecast, not a counted read, asked for by reviewers A and B before c1d's screen. No brain was taught and no new seed was
drawn: seeds 9900-9907 are the fixture seeds already exposed by G3 and G4 work. The tree is batch 3's head d6ee24f25 (it has
the event reader); the join-law columns of PR 102 were computed by its own rule.

**Result.** c1d would very likely stop at its screen, and A0 would fail it too. The three-way version is **not usable until
growth is fixed**; after that it is the better test. The blocker is in the engine and has two parts: the units it grows do not
tell texts apart by firing, and the join-law feed is too weak to carry units that do.

Reviewer B confirmed this with changes (2026-12-23, on 8244ad0d3), folded here. B's own fits match these in all 32
comparisons made (no units and planted units).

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
- This does **not** show that the units made scores worse. The same 135 units present from the start solve 4 of 8, so the
  growing-in-batches loop and its stopping rule are the likelier cause, and 0 against 3 of 8 is weak evidence (paired p = .25).

**Does the forecast deserve trust?** Run in the old order (grow first, one epoch per attempt) it reproduces all seven real rows of
`g9-c1d-fixture-rows-1223.txt` exactly: solved or not, attempts, units and held-out score. Those cover three seeds only.

## Why growth does not help here: two causes

1. **The unit source.** `CanonicalGrowthAdapter.grown_source` in `growth_loop.py` trains each unit with
   `trace_train([0.1] * n_in, 1.0, 12, 8.0, items, 0.05, 20, seed=key)`: the ungated rule, hard-coded, so no pose can change it (line 2604 at batch 4's 085bf9b6b, 2267 at batch 3's d6ee24f25, 2233 on main).
   On each seed 59 to 75 of the 135 units fire on **every** text and the rest never fire; none fires on some texts and not
   others. What varies is the spike time, by 1 to 4 steps, in 6 to 32 units. B redrew the units and found the same.
2. **The join-law feed.** The planted units fire on exactly the right triples, about 8 per text, yet change under 1 of 256
   reader lines per text on average.

B's controls on the same seeds, planted units, seeds solved of 8 (B's measurements, not rerun here):

| Strength of the planted units' feed | c1d | three-way |
|---|---|---|
| as recorded here (.32; units fire at step 4) | 1 | 0 |
| about the most G9's timing allows (.88) | 2 | 0 |
| 3 | 5 | 2 |
| 10 | 8 | 8 |
| read directly, without the reservoir | 8 | 8 |

Fixing one part alone is not enough on the three-way problem (B): the engine's own units solve 0 of 8 even with a feed 30 times
stronger, and units made selective for single texts by the file's gated rule solve 0 of 8 at every strength. Units must learn
what texts share.

## What this says

1. Do not spend the c1d screen yet. It would most likely end at "engine floor", with N0 near its stop line.
2. Do not register the three-way problem yet. It is not usable until growth is fixed, and then it is the better test: no units
   solve 0 of 8, good units with a strong feed 8 of 8 (B).
3. The blocker is growth, not the choice of problem. B's smallest fix: change the unit source, and either strengthen the feed about
   tenfold or let the reader read units directly. The feed law is settled, so changing it needs its own ruling.
4. B's bar before any screen: an offline pass on the three-way problem, real grown units at least 6 of 8 and no units at most 2.

## Limits

Units and lines are taken without the return context that teaching reads can carry. Eight exposed seeds, 12 held-out items each. The
three-way units were drawn with three-way labels under c1d's stream names; a registered problem would draw others.

Scripts: `g9-offline-record-1223.py.txt`, `g9-offline-fit-1223.py.txt`, `g9-offline-validate-1223.py.txt` (against the seven real
rows; the recording was repeated at `t_post_g` 15, the fixture's value). Rows: `g9-offline-fit-rows-1223.jsonl`.
Recordings: `/mnt/project-files/g9/offline-1223/` (`t13/` for every table here, `t15/` for the validation), sha256 of each file
in `g9-offline-recordings-1223.sha256.txt`. The record script rebuilds them.
