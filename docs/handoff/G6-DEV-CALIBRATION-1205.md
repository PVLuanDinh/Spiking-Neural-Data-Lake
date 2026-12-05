# G6 part (a): dev calibration read, 2026-12-05 (UNCERTIFIED, cloud run, dev seeds only)

A2 of the 2026-10-15 pre-data amendment asks to "validate [the old dev calibration] on permitted dev data
without quietly moving a fixed margin/window". This is that read. It moves nothing and is no verdict.

- Code: `sleep_pruner_census.dev_calibration` at 87f5b7d, run on branch head 3646ef4.
- Runs: live arm and dp_floor arm on the eight (a) dev seeds 12001-12008 (the plan's seed table), 900
  ticks each; a second live run on 12001 and 12002 for R0. Cloud box, 4 cores, a private NORD_HOME per run.
- Raw reader output: `g6-dev-calibration-1205/result.json`; runtime census: `census.json`.

| check | result |
|---|---|
| windows complete (P-DP, P-EY, P-LL), all 8 seeds | yes |
| P-EY pooled held-out totals | 1070, 1060, 1108, 1057, 1081, 1111, 1064, 1076 |
| frozen T_ref (1 / DELTA[P-EY]) | 1111 |
| largest dev total | 1111 (seed 12006): the frozen margin HOLDS, no amendment owed |
| R0 (repeat digest equal), seeds 12001, 12002 | equal on both |
| removals per run | P-DP 108 on every seed; P-EY 1 to 4; P-LL 8 on every seed; P-SR 0; P-LAKE 0 |
| dp_floor calls reaching its neutered `AttractorNet.sleep` | 0 on all 8 seeds |
| P-LL held-out reads | 40 of 40 on all three tasks, every seed |

## What follows

1. **P-EY margin**: holds as frozen. Nothing to amend.
2. **dp_floor is dead on every seed** (0 calls). This confirms A2's reading on the real tick path: the
   floor control never fires, so `campaign_a` refuses P-DP (`floor_calls == 0`). P-DP has no verdict until
   the reviewed sensitive control A2 asks for exists. Owed, not built here.
3. **P-LL sits at its ceiling** (40/40 everywhere). A sabotage twin can only be seen if removing the wrong
   prototypes lowers this number; with the live arm at the ceiling there is no room to see a benefit, only
   harm. Whether the sabotage twins (random, highest-utility) move it is not read here: that is the
   campaign's own C-check on its seeds. Flag for the reviewers before the deciding read.
4. P-EY removes 1 to 4 units per 900-tick run: its efficiency contrast rests on very few removals.

## Not done

No sabotage, OFF or twin arm was run (those are the campaign's, on its own seeds after T103). No test
battery was run on this code (see G6-BATTERY-OWED.md).

## P-LL twins (added 2026-12-05, amendment D; dev seeds 12001-12008, 900 ticks, code e8e8a86)

Three more arms per seed: OFF (`ll_neuter`), the random twin (`ll_random`) and the highest-utility-first
twin (`ll_sabotage`). Correct of 120 (3 tasks x 40). Raw: `g6-dev-calibration-1205/ll_twins.json`.

| seed | live | OFF | random twin | highest-utility twin | work live | work OFF |
|---|---|---|---|---|---|---|
| 12001 | 120 | 120 | 80 | 120 | 305,280 | 593,280 |
| 12002 | 120 | 120 | 80 | 120 | 316,800 | 622,080 |
| 12003 | 120 | 120 | 80 | 120 | 316,800 | 622,080 |
| 12004 | 120 | 120 | 80 | 120 | 316,800 | 622,080 |
| 12005 | 120 | 120 | 100 | 120 | 308,160 | 604,800 |
| 12006 | 120 | 120 | 100 | 120 | 308,160 | 604,800 |
| 12007 | 120 | 120 | 80 | 120 | 316,800 | 622,080 |
| 12008 | 120 | 120 | 80 | 120 | 308,160 | 604,800 |

What it shows, on dev data only (no verdict):

1. **No benefit is visible**: live equals OFF at the ceiling on every seed.
2. **The random twin loses on every seed** (one or two whole tasks fall to 20 of 40), so the read can see
   a bad prune.
3. **The highest-utility twin cannot lose**: 120 of 120 on every seed, identical to live. Mechanism,
   reproduced on a standalone `LifelongConsolidator`: each class holds two prototypes, the twin removes
   the higher-utility one of each pair and leaves one per class, which still classifies every test item.
   Under ruling 31 (both twins must lose) the frozen decision would refuse P-LL as blind (R2, a
   degenerate contrast), whatever P-LL does. Amendment D's condition is met: a harder held-out set or a
   re-specified twin is owed before any confirmatory seed.
4. **Executed work**: live does about half of OFF's classify work on every seed (the budget of 6 units
   against 12). If R2 could be passed, the "efficient" branch is where P-LL would land.
5. Instrument gap: the highest-utility twin's removals are recorded as 0, because the removal recorder
   wraps the class method and the twin is an instance patch. It removed the same 8 units as live in the
   standalone reproduction. Not fixed here; no decision reads that number.

## P-LL harder set: the choosing read (added 2026-12-05, amendment F; rule committed first at 38afb90)

Only the highest-utility-first twin was read, standalone, on dev seeds 12001-12008
(`sleep_pruner_census.ll_twin_sweep`). Correct of 120 per seed. Raw: `g6-dev-calibration-1205/ll_twin_sweep.json`.

| sigma | 12001 | 12002 | 12003 | 12004 | 12005 | 12006 | 12007 | 12008 |
|---|---|---|---|---|---|---|---|---|
| 0.06 to 0.25 | 120 | 120 | 120 | 120 | 120 | 120 | 120 | 120 |
| 0.30 | 119 | 120 | 118 | 119 | 119 | 118 | 120 | 120 |
| 0.35 | 118 | 119 | 118 | 119 | 120 | 119 | 120 | 119 |
| 0.40 | 118 | 116 | 117 | 115 | 115 | 111 | 118 | 119 |
| 0.50 | 96 | 110 | 108 | 110 | 102 | 104 | 107 | 109 |

**Outcome under F's rule: no grid value puts the twin at or under 108 on every seed** (at 0.50 three
seeds read 110, 110 and 109). P-LL is REFUSED as blind; no further value was tried and the live, OFF and
random arms were not read on any harder set. `LL_SIGMA = None` in the instrument and `campaign_a` refuses
P-LL by name.

Note for whoever re-opens it: the twin falls only where noise is large enough to make ANY single-prototype
classifier err, which is why it tracks the noise and not the prune. Raising the grid further would be a new
rule after the read, which F forbids here.
