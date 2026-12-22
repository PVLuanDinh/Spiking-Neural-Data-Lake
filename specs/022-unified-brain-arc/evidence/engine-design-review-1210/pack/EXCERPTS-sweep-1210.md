# Evidence excerpts found by the freshness sweep (2026-12-10, 19:05 to 19:25 CST)

Byte-exact copies, made by a script from git objects. Nothing here is this thread's wording except the headings and this
introduction.

**Why this file exists.** Twice on 2026-12-10 this thread built on a copy of another thread's record that was older than
the record itself. After the second time it compared every excerpt source in this folder with the same path on
`origin/main`, on all 66 pull request heads and on all 298 remote branch heads (`pack/freshness-sweep-1210.md` has the
script and its output). Where a newer version existed, the parts that bear on the design are copied below. The blocks
of `EXCERPTS-join-picking-1210.md`, `EXCERPTS-other-branches-1210.md` and `EXCERPTS-after-d21-1210.md` stay as they are:
each is exact for the commit it names. Where a block below is newer than one of them, the block below is the one to read.

**The heads these were read at.** Every one of them is a branch that is not on `main`, uncertified, and still moving.
The owning thread's own record is the authority, and a later commit there replaces what is copied here.

| Owner | Pull request | Head read | Last fetched (CST) |
|---|---|---|---|
| Join-caller thread | 31 | e8739c2e5 | 19:22 |
| Join-caller thread, read again for Part 10 | 31 | 5b483172f | 19:41 |
| Join-caller thread, read again for Part 11 | 31 | eeb06db64 | 19:59 |
| Join-caller thread, read again for Part 12 | 31 | bea314b3a | 20:19 |
| G3 thread | 23 | f9492207b | 19:22 |
| G3 landing branch `claude/land-g3-main-1210` | none | 2d709726d | 19:10 |
| Reader thread | 46 | 33ca19cd0 | 19:22 |
| G5 thread | 25 | 59fdf84de | 19:22 |
| Steps 6 to 8 and G2 thread | 19 | 5fa64d47e | 19:10 |
| G6 thread | 24 | 83392dc3a | 19:10 |
| Battery-owed thread | 66 | 4e11567cd | 19:22 |
| R2 thread | 55 | 815445e0e | 19:22 |
| Steps 6 to 8 thread (read length, F32) | 48 | ae2306a69 | 19:29 |
| `origin/main` | | 6380fd807 | 19:22 |

Pull request 66 moved twice between the first build of this file (785fca46e, 19:14) and the fetch at 19:22. Blocks Z26
and Z27 are from the newer head. The join branch's 56-seed refit read had not been published at 19:22. It was committed
there at 19:26, and a replay-coverage read followed by 19:40. Both are in Part 10, read at 5b483172f. Between the two
join heads no file that Parts 1 and 9 copy was changed (only `read.py`, `feed_readout.py` and `tests/test_join_dose.py`
were modified; everything else was added). One more commit at 19:42 added the reviewers' signature and a note for Luan
to the replay-coverage result. It is in Part 11, read at eeb06db64. Two more commits, at 20:11 and 20:14, answer questions
this thread sent through the coordinator. They are in Part 12, read at bea314b3a.

# Part 1: the join thread (pull request 31) after f55cbc925

## Z1. Retention dose read: confirmatory result, whole file

Source: `pull/31:docs/handoff/join-dose/confirm/RESULT-1211.md`, lines 1,48 (commit e8739c2e5).

````text
# Retention dose read: confirmatory result (2026-12-11)

Seeds 48447-48478 (32, SEEDS.md line 137, board 5db531f), read once. Driver: `pilot.py --confirm` from
a detached checkout at 33d9945b (code identical to the line's 5d4ba5cd; the two later commits change
only the line's item 4 wording). Margins are the pilot's, from BORN reads at 8914df0f (rank1 0.0212,
multi 0.0444). Reader: `read.py confirm`, output `READING.json`.

## Instrument checks

NOCOIN equals the born read exactly on every seed, mark and gain. The coin moves the born raster at
512 on every seed. Every join met the law. No seed is void.

## Result: HARM in all four cells

COIN - NOCOIN, five-gain mean MC_Z on the frozen born readout, n = 32:

| cell | mean | upper bound (0.025/4) | lower bound (0.025) | label |
|---|---|---|---|---|
| rank1 @ 512 | -0.096 | -0.082 | -0.106 | HARM |
| rank1 @ 1,024 | -0.105 | -0.092 | -0.115 | HARM |
| multi @ 512 | -0.102 | -0.090 | -0.111 | HARM |
| multi @ 1,024 | -0.126 | -0.111 | -0.137 | HARM |

The born MC on these seeds is rank1 0.208 and multi 0.355. At 1,024 units, re-pointing removes about
half of rank1's memory and about a third of multi's. The loss starts at the first mark: -0.058 and
-0.064 at 320 units. Input gain 1.0 alone (report only): rank1 -0.141 at 512 and -0.160 at 1,024;
multi -0.136 and -0.195.

## Claim, in the line's scope

Re-pointing toward seed-law joiners at input gains 0.1-10 (five-gain mean) costs an already-fitted
readout on the born pool memory beyond the margin, at 512 and at 1,024 units, on E1's rank1 and multi
streams. Seed-law joiners fire unevenly (COIN at 1,024, gain 1.0, median over seed and stream:
median 0.09, p90 0.90, max 0.97; gain 0.1: median 0, p90 0.26). Grown units' rates on this pool are
not measured, so this read gives no bound, upper or lower, on the cost for grown joiners. The NOCOIN
arm's bystander read on grown units is the check.

The loss is measured on a frozen readout, so whether a sleep-time refit recovers it was not
measured.

Disclosure (C+D, 2026-12-11 ~01:02Z): the born readout fits 256 features plus bias on 299 training
rows, an overfit regime. The born MC of 0.208 / 0.355 are low-data levels, not comparable with E1's
well-posed numbers; the paired HARM stands.

Signed by C and D (2026-12-11 ~00:55Z; both recomputed the means from the arms files).

Under decision 2, a retention cost of re-pointing is Luan's trade. The live coin stays OFF
(REPOINT_RULE).
````

## Z2. Retention dose read: pre-confirmatory line, whole file

Source: `pull/31:docs/handoff/join-dose/PRE-CONFIRMATORY-LINE-1211.md`, lines 1,36 (commit e8739c2e5).

````text
# Dose read: pre-confirmatory line (2026-12-11, C+D rulings on the pilot, union)

Binds the confirmatory run of DOSE-READ-PREDATA-DRAFT-1211.md r1. Committed before the block is
claimed. The pilot (seeds 48443-48446, result cf6a9262) is never counted. Margins stay the pilot's,
committed from BORN reads alone at 8914df0f (rank1 0.0212, multi 0.0444).

1. **n = 32** (the larger stream's n on the upper 80% bound of the pilot SD, the 5a form; rank1 26,
   multi 32). Two reasons: a 4-seed SD is unstable, and section 5 sizes at one-sided 0.025 while HARM
   is tested at 0.025/4. The plain-SD n (12) is printed beside, report only.
2. **Erratum "g = 4".** It was a category error: g = 4 is the TUNED pool's synaptic scale, not one of
   E1's input gains (0.1, 0.3, 1.0, 3.0, 10.0). The named cell is input gain 1.0, report-only. The
   five-gain mean stays the primary.
3. **Labels.** HARM and NO-HARM are unchanged. Then by the mean: below -margin = **LOSS BEYOND
   MARGIN, NOT SHOWN**; in [-margin, 0) with neither bound crossing = **LOSS WITHIN MARGIN**; otherwise
   NOT SHOWN (never a null). The pilot table reads "pilot, unlabelled".
4. **The disclosure binds the claim.** Every claim says "re-pointing toward seed-law joiners at input
   gain ...", never re-pointing in general. The joiners' firing-rate distribution (quantiles 0, 10,
   50, 90 and 100%) is reported at each mark and gain (`joiner_rate_quantiles_by_gain`). Scope sentence,
   amended wording (C+D, 2026-12-11 ~00:51Z, D's sentence) replaces "upper-side estimate for sparse
   grown units":

   "Seed-law joiners fire unevenly at input gain 1.0. The median joiner fires on 4-13% of ticks and
   the top tenth on 88-98%, against a born mean of 0.41 (pilot/JOINER-RATES.json). Grown units'
   rates on this pool are not measured, so this read gives no bound, upper or lower, on the cost for
   grown joiners. The NOCOIN arm's bystander read on grown units is the check."

   Background: the pilot's first disclosure ("fire on nearly every tick") was generalised from one
   unit (unit 301 of dev seed 0, 600 of 600 ticks); the pilot distribution is above. C's optional
   report-only split by joiner rate (above or below p90) is NOT added: MC is a pool-level read, and
   no split was defined before the run.

## Run

Driver: `docs/handoff/join-dose/pilot.py --confirm <out> <seeds>` (COIN and NOCOIN only) from a
detached checkout at this line's commit. Reader: `read.py confirm <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
Section 3's checks void a seed by name. The 32 seeds come from the board after this sha.
````

## Z3. Retention dose read: pilot result (never counted), whole file

Source: `pull/31:docs/handoff/join-dose/pilot/RESULT-PILOT-1211.md`, lines 1,50 (commit e8739c2e5).

````text
# Dose read pilot: result (2026-12-11, never counted)

Driver b6dead20 (detached checkout), seeds 48443-48446 (SEEDS.md line 136, board 5ce2ce1, DEV only),
arms COIN, NOCOIN, PLANT-FLIP, five gains, marks 256-1,024. Margin committed from BORN reads alone at
8914df0f before any arm value was opened (rank1 0.0212 = 10% of born MC 0.212; multi 0.0444 = 10%
of 0.444). Reading: `READING.json` (read.py full, margin sha checked).

## Instrument checks (section 3)

- NOCOIN exact zero: held on every seed, stream, mark and gain (0 spike differences, MC identical).
- Coin moves the born raster at 512: every seed. law_met: every join met the law. No void seed.
- Planted one-entry re-point (red, tests/test_join_dose.py): fires. PLANT-FLIP vs NOCOIN at 512:
  HARM on both streams, so the plant fires and the read may run.

## COIN - NOCOIN (five-gain mean MC_Z, frozen born readout; 4 seeds): pilot, unlabelled

The labels below were printed by the r1 rule. Under the pre-confirmatory line (item 3), pilot cells are
unlabelled; multi's "LOSS WITHIN MARGIN" would read "LOSS BEYOND MARGIN, NOT SHOWN" under the new rule.

| mark | rank1 | multi |
|---|---|---|
| 320 | -0.062 | -0.092 |
| 384 | -0.072 | -0.121 |
| 512 | -0.091 (HARM) | -0.148 (LOSS WITHIN MARGIN*) |
| 768 | -0.101 | -0.162 |
| 1,024 | -0.114 (HARM) | -0.149 (LOSS WITHIN MARGIN*) |

Gain 1.0 alone is worse at every mark (rank1 -0.134 at 512, -0.183 at 1,024; multi -0.211, -0.251).
The coin re-points ~2,000 born-pool entries by 512 and ~6,000 by 1,024 per seed. At 1,024 the loss is
about half of the born rank1 memory and a third of multi's.

*The label rule as signed (mean below 0, neither bound crosses) names multi "LOSS WITHIN MARGIN"
although its mean is over three times the margin: at four seeds the 0.025/4 bound is too wide for HARM.
Raised with C+D as a wording question; the pilot is never counted either way.

## Sizing (section 5)

From the pilot SD at 1,024: rank1 n 10, multi n 12, so n = 12 (floor 8, under cap 106). On the upper
80% SD bound (report only, the 5a form): 26 and 32.

## Questions for C+D

1. The confirmatory block: n = 12 by the signed text, or 32 by the 5a upper-bound form.
2. The "g = 4" named cell: g = 4 is the TUNED pool's synaptic scale, not one of E1's input gains
   (0.1-10). The driver names input gain 1.0 (the brain's gain) instead, as a reading, not a fold.
3. The multi label name (above).
4. Disclosure: at gain 1.0 a seed-law joiner can fire on almost every tick (unit 301 of seed 0 fired on
   600 of 600 ticks; born mean rate 0.41). CORRECTED in PRE-CONFIRMATORY-LINE-1211.md item 4: that
   is the top tenth only; the median joiner fires on 4-13% of ticks. A born entry re-pointed at a joiner then hears a
   near-constant source. Grown units may fire differently (section 6).
````

## Z4. Refit-recovery read: pre-data text, whole file

Source: `pull/31:docs/handoff/join-dose/REFIT-RECOVERY-PREDATA-DRAFT-1211.md`, lines 1,109 (commit e8739c2e5).

````text
# Refit-recovery read: pre-data text, r1 (2026-12-11, SIGNED by C and D on these folds)

r1 folds C+D's six conditions of 2026-12-11 ~00:57Z on r0 (34242a23).

Asked by the coordinator (2026-12-11 ~00:55Z) after the signed dose read (PR 31 95a519d3 / 960f0061:
HARM in all four cells on a FROZEN born readout). The question decides what Luan's trade is. Dev-only:
throwaway pools, no live brain, no lake; the live coin stays OFF (REPOINT_RULE). Nothing is built or
run before C+D sign and seeds are claimed.

## 1. Question

After seed-law joins with the coin, does a sleep-time refit of Z's readout win the lost memory back,
compared with the same refit on the same joins without the coin?

## 2. Design (same law as the dose read unless named)

- Pools, joins, seeds law, COL 8:1 signs, streams rank1/multi, five input gains, marks 256-1,024, arms
  COIN and NOCOIN: exactly as DOSE-READ r1 and its pre-confirmatory line (driver `dose_snapshots`).
- **Refit (the new arm form).** At each mark, on a fresh copy of the mark's pool, the stream runs once;
  Z's ridge readout is refit on the training half (E1's law: delays 1-5, ridge 1e-2, bias) and scored
  on the held-out half, i.e. `e1_capacity` on the mark's raster. This stands for a sleep refit that
  replays the stream's training half. Disclosed: the refit sees the same training data the born fit
  saw, so it is the BEST a replay refit can do; a sleep with less of the stream recovers at most this.
- **Feature sets.** Primary: units 0..255 (the lines today's readers read; posed readers hold only born
  lines while R2 is held). Report only: all units 0..N-1 (the joiners' lines added).
- **Cells per seed, stream, mark:** COIN-FROZEN and NOCOIN-FROZEN (the dose read's values,
  recomputed), COIN-REFIT and NOCOIN-REFIT (born lines), COIN-REFIT-ALL and NOCOIN-REFIT-ALL (report).

## 3. Measures and labels

- **Primary contrast:** COIN-REFIT - NOCOIN-REFIT (born lines, five-gain mean MC), at 512 and 1,024,
  both streams: 4 cells. Margins: the dose read's, committed from BORN reads at 8914df0f (rank1 0.0212,
  multi 0.0444); the born definition is the same. Labels, quoted word for word from the
  pre-confirmatory line (PRE-CONFIRMATORY-LINE-1211.md) item 3:
  "HARM and NO-HARM are unchanged. Then by the mean: below -margin = **LOSS BEYOND MARGIN, NOT
  SHOWN**; in [-margin, 0) with neither bound crossing = **LOSS WITHIN MARGIN**; otherwise NOT SHOWN
  (never a null)." HARM and NO-HARM are DOSE-READ r1 section 4's: HARM when the one-sided
  1 - 0.025/4 upper bound is below -margin; NO-HARM when the 97.5% lower bound is above -margin.
- **"Refit recovers to N"** = NO-HARM in all four cells. **"Refit does not recover"** = HARM in any cell.
- **Recovered fraction (report, C+D fold 2):** at 512 and 1,024 only. Per seed,
  (COIN-REFIT - COIN-FROZEN) / (NOCOIN-REFIT - COIN-FROZEN). Seeds whose frozen loss
  (NOCOIN-FROZEN - COIN-FROZEN) is below the margin are listed and excluded (not divided), and the
  excluded count is named. Reported: median, quartiles and the per-seed minimum.
- **Refit gain (report, C fold 3):** where COIN-REFIT exceeds NOCOIN-REFIT, the excess is reported as
  "refit gain", report-only. It is no credit for re-pointing; the NOCOIN arm's gain read owns that.
- **All-lines refit (D fold 5):** COIN-REFIT-ALL - NOCOIN-REFIT-ALL goes to Luan beside the primary,
  report-only, never counted.
- Input gain 1.0 cell, report only. Joiner firing-rate quantiles reported as in the dose read.
- Scope words bind the claim as in the line's item 4 (toward seed-law joiners; no bound for grown
  joiners; the readout's training data are assumed available at sleep). A "recovers" claim carries C's
  sentence (fold 1), word for word: "a recovers result makes the coin's retention cost
  refit-dependent, conditional on replay coverage and a per-readout refit at sleep; it does not by
  itself make the coin cost-free."

## 4. Instrument checks (seed VOID by name, or the read is not run)

- **Exact zero, NOCOIN-REFIT.** NOCOIN's born-line raster equals the born pool's bit for bit, so
  NOCOIN-REFIT equals the born MC exactly at every mark (and NOCOIN-FROZEN equals it too).
- **Coin moves the read** at 512 (as the dose read), and law_met on every join.
- **Refit can recover (negative-harm plant, dev seeds):** COIN's mark raster with its born columns
  permuted by a keyed order. The frozen read must fall (HARM vs NOCOIN-FROZEN at 512); the refit must
  equal the unpermuted COIN-REFIT within 1e-9 (ridge is permutation-equivariant). Shows a refit that
  should recover does.
- **Refit can fail (positive-harm plant, dev seeds):** COIN's mark raster with a keyed half of the born
  columns zeroed before the refit. It must read HARM vs NOCOIN-REFIT at 512 on both streams. Shows the
  read can see a loss a refit cannot win back.

Dated pre-data clarification (2026-12-11 ~00:58Z, C+D confirmed, before any pilot value): the
permutation plant's frozen reference is the UNPERMUTED COIN-FROZEN, not NOCOIN-FROZEN. The permuted
frozen read must fall from it by more than the margin, read as HARM by the section 3 label rule
(PERMUTE - COIN, frozen, at 512, both streams).

Amendment 1 (PROPOSED 2026-12-11 ~01:05Z, for C+D; pre-data, found by the build's red on dev seed 0
only, before any pilot seed was run): the positive-harm plant's half-ZEROED born columns RAISE the
refit MC at some gains (dev seed 0, NOCOIN at 256, rank1 by gain: clean 0.116/0.241/0.266/0.142/0.082,
half-zeroed 0.180/0.370/0.149/0.194/0.054). E1's refit has 257 features on 299 training rows, so
fewer features overfit less; zeroing is not a harm. Proposed instead: a keyed half of the born columns
each permuted in time (rung 5a's plant (i) law, `permuted_born_columns` at 0.5). Column count and
rates stay and the timing is gone. On the same dev fixture it lowers the refit at every gain (rank1
five-gain 0.170 -> 0.116, multi 0.333 -> 0.235). The arm is named HALFPERM. Disclosure that follows from the same
fact: the all-lines refit (up to 1,025 features on 299 rows) sits deeper in the overfit regime, so its
report-only contrast mixes the joiners' information with fewer-than-features rows; it stays
report-only.

## 5. Pilot, sizing, seeds

- Pilot: 4 fresh dev seeds, all cells and both plants. Never counted; the pilot table is unlabelled.
- Confirmatory: COIN and NOCOIN only, n for power 0.8 for NO-HARM at a true difference of 0 (one-sided
  0.025) on the upper 80% bound of the pilot SD of COIN-REFIT - NOCOIN-REFIT at 1,024, the larger
  stream's n, floor 8; the plain-SD n printed beside. Cap 64 (D fold 6): an upper-80% n above 64
  goes back to D before any claim. If the pilot's SD is 0 to
  numerical precision (refit recovers exactly), n = floor 8.
- Cost: the dose driver plus one extra fit per cell, under a minute per seed.

## 6. What it cannot say

- C's sentence (fold 1): "a recovers result makes the coin's retention cost refit-dependent,
  conditional on replay coverage and a per-readout refit at sleep; it does not by itself make the coin
  cost-free."

- Whether the brain's sleep has the stream's training data (replay buffer coverage is another row).
- Anything about posed-problem answers (none REACHES ANSWERS today) or grown joiners' rates.
- Whether a refit costs retention of OTHER readouts fitted on the same lines (one readout per stream).

## 7. Build points (after C+D sign)

`feed_readout`: `dose_arm` gains the refit cells (born lines and all lines) from the same raster;
`dose_reading` gains the REFIT contrast; the two plants live in tests (raster-level, keyed by seed).
Reds: exact-zero NOCOIN-REFIT, permutation plant recovers, half-zero plant reads HARM.
````

## Z5. Refit-recovery read: pre-pilot line, whole file

Source: `pull/31:docs/handoff/join-dose/REFIT-PRE-PILOT-LINE-1211.md`, lines 1,23 (commit e8739c2e5).

````text
# Refit-recovery read: pre-pilot line (2026-12-11 ~01:02Z, C+D joint ruling)

Binds the pilot of REFIT-RECOVERY-PREDATA-DRAFT-1211.md r1 (signed 7b692024) on seeds 48479-48482
(SEEDS.md line 138, board 1af4aa0). Build 9ade6213; this line's commit adds only the register items
below and this text. Pilot cells are never counted.

1. **HALFPERM replaces the half-zeroed plant** (Amendment 1, accepted). The swap was found on dev
   seed 0 only, by the build's red, before any pilot seed was opened. Gate: HALFPERM must read HARM
   against NOCOIN-REFIT at 512 on both streams, or the read is not run. The permute plant's frozen
   reference is the unpermuted COIN-FROZEN (dated clarification in r1 section 4).
2. **Disclosures.** The all-lines refit is overfit-confounded and report-only. The primary born-line
   refit (256 features plus bias on 299 training rows) is also in the overfit regime: the paired
   contrast is fair, but absolute MC levels are not comparable with E1's well-posed numbers. The same
   applies to the signed dose read: its born MC of 0.208 / 0.355 are low-data levels; its paired HARM
   stands.
3. **Register (i):** JOIN_GROWTH_LIMIT is a dated safety hold on the live join path only. Comment
   reworded ("live joins hold here until the drift ruling, never a capacity bound"); static red
   `test_join_growth_limit_is_read_only_on_the_live_join_path`.
4. **Register (ii):** dated line in the G9 campaign prereg draft (item 1's T117a gate withdrawn; G9
   pilots run with joins off; each pilot row records join count 0, else G9_POOL_WIDTH_CHANGED).

Run: `refit_pilot.py <out> 48479 48480 48481 48482` from a detached checkout at this line's commit;
read: `read.py refit <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
````

## Z6. Refit-recovery read: pilot result (never counted), whole file

Source: `pull/31:docs/handoff/join-dose/refit-pilot/RESULT-PILOT-1211.md`, lines 1,40 (commit e8739c2e5).

````text
# Refit-recovery pilot: result (2026-12-11, never counted, unlabelled)

Seeds 48479-48482 (SEEDS.md line 138, board 1af4aa0), DEV only. Run from a detached checkout at
38e8574c (the pre-pilot line's commit; build 9ade6213). Arms COIN, NOCOIN, PERMUTE (on COIN's pools),
HALFPERM (on NOCOIN's). Margins: the dose read's, sha 8914df0f (rank1 0.0212, multi 0.0444). Reader:
`read.py refit`, output `READING.json`.

## Instrument checks

- NOCOIN-FROZEN and NOCOIN-REFIT equal the born read exactly on every seed, mark and gain. Coin moves
  the read at 512 and law_met holds. No seed is void.
- **HALFPERM gate (pre-pilot line item 1): PASSES.** HARM against NOCOIN-REFIT at 512 on both streams.
- **PERMUTE:** the refit equals unpermuted COIN-REFIT within 1e-9 on every cell (the refit recovers
  what it should). The frozen fall below unpermuted COIN-FROZEN at 512 reads HARM on multi, but on rank1
  only "LOSS BEYOND MARGIN, NOT SHOWN": the mean is below -margin, but at 4 seeds the 0.025/4 bound
  does not cross. Under r1 section 4 as clarified ("read as HARM"), this half of the check FAILS on
  rank1. It is an underpowered pilot cell, not an instrument fault. C+D rule whether the read runs.

## COIN - NOCOIN at each mark (five-gain mean; in brackets input gain 1.0, report)

| mark | rank1 frozen | rank1 REFIT | multi frozen | multi REFIT | REFIT-ALL r1 / multi (report) |
|---|---|---|---|---|---|
| 320 | -0.072 | -0.012 (-0.017) | -0.055 | -0.000 (-0.043) | +0.002 / -0.004 |
| 384 | -0.071 | -0.024 (-0.041) | -0.074 | +0.005 (-0.029) | -0.030 / +0.010 |
| 512 | -0.096 | -0.013 (-0.016) | -0.095 | +0.017 (-0.100) | -0.020 / -0.010 |
| 768 | -0.103 | -0.002 (+0.014) | -0.104 | -0.019 (-0.130) | +0.010 / +0.008 |
| 1,024 | -0.111 | -0.006 (-0.015) | -0.113 | -0.017 (-0.105) | +0.026 / +0.043 |

Recovered fraction (512 / 1,024; no seed excluded): rank1 median 0.89 / 0.93, minimum 0.60 / 0.68;
multi median 1.13 / 0.84, minimum 0.57 / 0.28. Refit gain (report only, no credit): 1-2 seeds per cell,
up to +0.083. The refit's means sit inside the margins at the five-gain mean. At input gain 1.0, multi
still loses about 0.10-0.13 after the refit (report only).

## Sizing (r1 section 5)

Upper 80% SD bound at 1,024: rank1 n 49, multi n 56, so n = 56 (under cap 64). Plain SD: 18 and 20.
Sized at a true difference of 0, as the text says; multi's pilot mean at 1,024 is -0.017.

Disclosures (pre-pilot line item 2): all refits are in an overfit regime (256 features plus bias on 299
rows); the all-lines refit is overfit-confounded and report-only.
````

## Z7. Refit-recovery read: confirmatory line, whole file

Source: `pull/31:docs/handoff/join-dose/REFIT-CONFIRMATORY-LINE-1211.md`, lines 1,25 (commit e8739c2e5).

````text
# Refit-recovery read: confirmatory line (2026-12-11 ~01:06Z, C+D ruling)

Binds the confirmatory run of REFIT-RECOVERY-PREDATA-DRAFT-1211.md r1 (signed 7b692024), after the
pre-pilot line (38e8574c) and the pilot (f80f6c8d, never counted). Committed before the seeds are
claimed. n = 56 (upper 80% SD bound, multi; rank1 49; cap 64). Margins: the dose read's, sha 8914df0f.

1. **The PERMUTE check moves onto the confirmatory seeds.** Reason, named: on the pilot, rank1's
   permuted frozen read fell below unpermuted COIN-FROZEN by more than the margin in the mean but read
   only "LOSS BEYOND MARGIN, NOT SHOWN" at 4 seeds (multi read HARM). On the 56 seeds, the PERMUTE
   frozen read must fall from the unpermuted COIN-FROZEN with the label HARM on both streams at 512;
   otherwise the whole read is VOID and unlabelled (`refit_reading` sets read_void
   PLANTS_DID_NOT_FIRE and drops every label; red
   `test_a_plant_that_does_not_fire_voids_the_whole_refit_read`).
2. **Re-checked on the same 56 seeds:** NOCOIN exact zeros (frozen and refit), HALFPERM HARM against
   NOCOIN-REFIT at 512 on both streams, and the PERMUTE refit equal to COIN-REFIT within 1e-9. Any
   failure voids the whole read the same way (seed-level checks void their seed by name, as before).
   So the confirmatory runs all four arms (COIN, NOCOIN, PERMUTE, HALFPERM).
3. **Recovered fraction:** the per-seed minimum and the count of seeds below 0.5 (`below_half`) are
   reported beside the median and quartiles, at 512 and 1,024.
4. **Luan's note** keeps the input gain 1.0 result beside the primary. If the primary reads
   "recovers", it must say that recovery at gain 1.0 is not shown for multi (pilot: multi still lost
   0.10-0.13 after the refit at gain 1.0).

Run: `refit_pilot.py <out> <56 seeds>` (no --confirm: all four arms) from a detached checkout at this
line's commit; read: `read.py refit <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
````

## Z8. The live caller: the re-pointing rule and the growth hold, as reworded

Source: `pull/31:src/snn_data_lake/growth/feed_readout.py`, lines 474,485 (commit e8739c2e5).

````text


#: C+D 2026-12-11 (connection-picking checks, PR 31 c919c183), item 1: a live join re-points no old
#: entry until a read attributes a gain to re-pointing itself (read (b), the NOCOIN arm). The live
#: caller joins with coin=False, so a joined unit gets its feed's place and row N only, no incoming
#: recurrent entries; every such row carries this text.
REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"
#: C+D 2026-12-11 (owed gap): mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1 mix
#: crosses 0.051 between 1,024 and 2,048 units. Live joins hold here until the drift ruling, never a
#: capacity bound (C+D 2026-12-11: a dated safety hold on the live join path only; the ruling changes
#: the sign forcing or accepts it on a measured mean-weight-vs-N read).
JOIN_GROWTH_LIMIT = 1024
````

## Z9. G9 campaign draft: the dated line that unbinds the join from the first pilot

Source: `pull/31:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 386,386 (commit e8739c2e5).

````text
Dated 2026-12-11 (C+D joint ruling, register item ii; written by the join-caller thread, PR 31): T117a NOT bound: G9 pilots run with joins off (born 256 pool); if a contrast later adopts joins, G9 re-gates on G9_POOL_WIDTH_CHANGED first. Item 1's "T117a ticked ... GATES the first pilot, launcher D-92" is withdrawn: D-92 need not wait on T117a. Each G9 pilot row records the pool's join count, which must be 0; a non-zero count refuses the row via G9_POOL_WIDTH_CHANGED. Reasons: the join stays unwired on the live path until a contrast exists (2026-12-05 11:33Z), and the join coin's retention cost is signed HARM (docs/handoff/join-dose/confirm/RESULT-1211.md).
````

# Part 2: the G3 pre-registration as it stands on the G3 thread (pull request 23)

## Z10. Amendment (d), head: the binding law for posed-path projections

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1393,1398 (commit f9492207b).

````text
## DATED PRE-DATA AMENDMENT 2026-12-05 (d): the binding law for posed-path projections (DRAFT for reviewers C and D)

Status: DRAFT text, pre-data (no confirmatory seed of G3, G9 or the join contrast has run). Decided by reviewers C
and D over three debate rounds (coordinator relay 2026-12-05 09:32Z); written here ONCE, to be cited by the G9
re-cut and the join contrast (PR 31), never restated there. Not in force until C and D confirm this wording.
Nothing is built by this amendment.
````

## Z11. Dated line: the join is held back, so feed columns are long-lived

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1463,1468 (commit f9492207b).

````text
**Dated line 2026-12-05 (reviewers C and D, three rounds, signed 11:33Z; pre-data): the join is HELD BACK.**
The join stays unwired on the live path until a multi-turn contrast exists, so feed columns are LONG-LIVED.
The sparse law stays primary. While the join is held back the dense fallback is NOT available: a pool that
fails the out-degree pin REFUSES. Two costs are now owed as measurements: the per-tick feed cost as units
accumulate, and the admission journal writing the feed record per event. Nothing running at 256 units
changes.
````

## Z12. Addendum (g): unhelpful admitted units and the reading of a null

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1515,1529 (commit f9492207b).

````text
## DATED PRE-DATA ADDENDUM 2026-12-05 (g): unhelpful admitted units and the reading of a null (reviewer B; no G3 seed read)

- **Observation (not G3 data).** G4 Part D's dilution sweep (PR 36 at d306a471; bare learner, plasticity stack
  off, fixture/dev seeds, the two C16 witness units plus D random decoys read through the same port): solved
  of 8 seeds was 8 at D = 0, 6 at D = 8, 5 at D = 26 and 0 at D = 52. With the present learner, units that do
  not help can block a solve that the helpful units alone would give.
- **Rule, fixed before any confirmatory G3 seed.** A G3 NULL (an arm that does not solve, or a contrast that
  is not met because an arm fails) in an arm that ADMITTED units reads **INCONCLUSIVE AS TO CAUSE**: it cannot
  separate "the source proposed no useful unit" from "useful units were admitted and diluted by unhelpful
  ones". It gets no disposition (no deletion, no "growth does not help") on that reading alone. This stands
  beside addendum (f)'s rule for the unreadable LEARNING_RULE_DEFICIT; either one is enough to withhold a
  disposition.
- **What it does not touch.** A MET result is read as registered. An arm that admitted NOTHING is not covered
  by this line. The registered score, penalties and statistics are unchanged; this line governs only what a
  null may be said to show.
````

## Z13. Amendment (i): the early stop on refused trials

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1596,1622 (commit f9492207b).

````text
## Amendment (i), 2026-12-05 (dated, PRE-DATA): the early stop on refused trials (changes the loop's stop rule; no G3 data read)

Signed in form by reviewers A and B (relay 2026-12-05 17:19Z). r2: both confirmed the r1 text at 009a536f
with the corrections folded here (relay 17:26Z); the code lands on this r2 text. It applies only to a problem posed with held problems (a pose row
carrying `held`); a run with no held problem is unchanged, row for row.

1. **The rule.** Inside one run, when two trials IN A ROW are refused at the commit for retention (two
   `taught_trial_refused` rows with reason "retention: ..." and no `taught_commit` row between them), the
   run ends there. The problem is paused UNSOLVED and stays open; nothing is closed and the home is not
   VOID. The count starts at zero in every run and goes back to zero at every commit. A trial row written
   by the crash rule (reason "unfinished trial: ...") is not a retention read and does not count. A
   refused trial that had no births (an attempt alone whose teaching lost a held item) DOES count.
2. **"Two" is a chosen value, declared here, with its reason.** One refusal can be one unlucky batch (each
   batch is a new draw of candidates). Two in a row is the smallest count that is more than one batch.
   Every further refused trial writes nine permanent birth rows and nine retire rows on the lake and
   teaches epochs that are then undone, for no kept change, so the stop is set at the smallest count that
   is not a single draw. The value is NOT fitted: the only reads seen before it was written are dev seed
   9000 (five of five trials refused, a fixture) and the count-only seeds 9100-9105, and it rests on
   neither; a larger value would not have changed any of those runs' endings. It does not move after any
   block is read; a change is a new dated amendment written before the data it would apply to.
3. **The disposition row.** ONE durable row, kind `taught_blocked`:
   `{problem_id, disposition: "blocked by retention", refused_trials, budget_unspent}`, written in BOTH
   cases, so there is one reader: (a) the early stop of line 1; (b) a run that ends paused with its last
   trial refused for retention without two in a row (a budget that runs out on a refusal).
   `refused_trials` is the number of retention-refused trials in this run. `budget_unspent` is the drawn
   budget minus the units spent under it, at the end. `Grower.blocked_by_retention` reads this row and
   nothing else: a crash-rule trial row followed by a pause is not "blocked by retention".
````

## Z14. Named dependency: the eligibility screen must be rerun under the adopted reader

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1683,1692 (commit f9492207b).

````text
**Named dependency, dated 2026-12-05 (reviewers C and D, relay 19:26Z; logged, nothing changed, nothing
adopted).** On the T131 readout-encoding contest's fixture pools (PR 46 at aa4640af) all four event-code
reader arms solve i.S0C1 on 10 of 10 seeds and c1d on 2 to 3, where today's reader (13-line window) solves
0 of 10 of each, and no shuffled run solves. So part of what was diagnosed as "needs growth / capacity
deficit" may be the old reader's window. Consequence for this plan: the c1d and i.S0C1 eligibility screen
for G3 (and for G9) must be RERUN under whichever reader is adopted before any grown-arm contrast is
read, or growth may be credited for the reader's gain. The contest's regression test was void and is
being re-cut; no encoding is adopted today. This stands beside the C+D hold line (no confirmatory block
through the posed learner until the readout encoding row decides) and the C16 re-run on G2's repaired
stack.
````

## Z15. Design input: over-growth harm from the unit source

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1694,1709 (commit f9492207b).

````text
**Design input (dated 2026-12-06; finding signed by A+B, relayed 04:49Z): over-growth harm from the unit
source.** RSI's arm-path look on the capacity family was report only: PR 28 abf0b65d, seeds 9920/9921
(EXPOSED), cell a, unprotected.
- The TARGETED source almost never admits a lifting unit: 2 of 1,476 units (SHAM 0 of 1,647).
- About 98% of units fire on all 4 items or on none.
- Every run in both arms grew 9 to 45 units where k* = 1 suffices, which is HARM under that look's
  criteria.
- TARGETED solved 3 of 64 by an unmeasured mechanism (possibly item-dependent latency; RSI's why-look
  is pending).
- 48 runs read REFUSED on the old stack-OFF-only refusal (they predate the carried certificate).

Owed, as a design input to this loop: units admitted beyond k* are reported beside every growth result
(batch 1, or excess over k*). The unit-source design row is the G3 runners thread's (A+B: P2, one
source; if error-directed, T13's revival rules apply as a new row with both dev blocks exposed). Its
first candidate (A) places thresholds between the items' drives, so a unit can fire on exactly one or
exactly three items. The row waits on RSI's latency why-look and on the posed trial fork's grower half.
````

# Part 3: the sleep install as built (pull request 23)

## Z16. Sections 9 to 11: the two reviews and the build record

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md`, lines 109,176 (commit f9492207b).

````text
## 9. r1: B's folds (2026-12-07 21:13Z, relayed by the coordinator). A has not reviewed yet.

B confirms r0 as a design, unbuilt until Luan chooses, with four folds. B still records it as the losing
option to learning.
- **F1 (MEDIUM), atomic install.** The install happens inside the night's single atomic commit point, with
  the `consolidate` row written ahead of the weights. Red: kill between staging, journal and install, then
  restore. The result is the full install or none, byte-equal to an unkilled twin.
- **F2 (MEDIUM), never counted as learning.** Installed solves never count toward learning or growth claims.
  GROWTH >= 6/8, SHAM/BARE, and the L1/L3 tallies count them apart, by name. Red on the reading.
- **F3 (LOW).** The row records the overwritten weights (or their digest) and the replay position.
- **F4 (LOW).** Installed readers have no band headroom: the separator sits at |w| = w_max (sec 1 step 0:
  max |w| 4.0), so any later teaching on them can only move inward.
- B's answers: Q1 at the cap; Q2 refuse composites; Q3 install the exact separator; Q4 one install per
  night until a timing row sizes it (all as recommended).

## 10. r2: A's review (2026-12-07 21:15Z, relayed). A confirms this as the version for Luan.

A agrees with Q1-Q4 as answered in sec 9, with these changes. Still design only.
- **F2 reworded.** Not "never counted as learning". The solve carries its own label, **SOLVED-INSTALLED**,
  kept apart from SOLVED-LEARNED and from growth. Every reading reports the two separately. Red on that
  split (it replaces sec 9's F2 red).
- **Red 10, exact or refused.** Q3's exact install is refused by name (`INSTALL_OUT_OF_BAND`) when any
  separator weight lies outside the band. It is never clipped.
- **Red 11, confirm before stamp.** After the install, a held read must show 8/8 ahead by D1 before the
  solved stamp is written. Otherwise the install is refused by name (`INSTALL_NOT_CONFIRMED`) and rolled
  back.
- **Red 12, capacity goes to growth.** No install on any CAPACITY certificate; that reader goes to growth.
  (This sharpens red 2 to name the routing.)
- **Replay condition, confirmed present.** Sec 4: the journaled `consolidate` op carries the installed
  weights. Replay applies them and never re-solves (red 5 plants a raising certificate). This is B's
  condition 3.

## 11. Build (PR 23; reds 0514d70f in their own commit first; Luan's yes to the build 21:46Z)

- `posed_problem`: `CONSOLIDATE_OPS = ("consolidate",)`, `CONSOLIDATE_V = "certificate_install_v1"`,
  `INSTALLED_PROVENANCE`, `SOLVED_INSTALLED` / `SOLVED_LEARNED`, `CONSOLIDATE_PER_NIGHT = 1`.
  `reader_weights_digest` (float.hex rows, F3), `cone_sensitivity` (branch K's float `cone_core` with
  every PSP entry 1 ulp up, 1 ulp down and four seeded random +-1 ulp patterns, as the a36b0c58 nudges),
  `consolidate_certificate(actor, episodes, labels)` (a FRESH `diagnose_posed` on the actor's own posed
  keys, digests, arm and rule, every label neuron taught; the record carries kind, margin, T, w_max,
  digests, `at_resolution`, `sensitivity_split`).
- `posed_source`: the `consolidate` row (fields op, problem_id, consolidate_v, night, rows, certificate
  with kind SEPARABLE_IN_CONE, guards, overwritten {digest, replay_position}); a solve row may carry
  `provenance` = INSTALLED_PROVENANCE only. Older builds refuse both (unknown op / field set).
- `PosedActor`: `consolidate_check` (CONSOLIDATE_COMPOSITE, _SOLVED, _INSTALLED, _BELOW_CAP);
  `validate_effect` on a consolidate row adds the shape, INSTALL_OUT_OF_BAND and CONSOLIDATE_STALE
  (the reader's weight digest and last event id must equal the row's `overwritten`, live and at replay);
  the router `effect` sends the op to `_consolidate`, which writes the rows and records
  `factory["installed"]` (night, provenance). No PR 59 pinned function is edited (`_effect` untouched).
- `Brain.consolidate_posed(problem_id, *, night)`: the one transaction (CONSOLIDATE_LIVE first; budget
  counted per night; CAPACITY kinds -> CONSOLIDATE_CAPACITY_TO_GROWTH, counted; CONSOLIDATE_KIND,
  _SPLIT, _MARGIN, INSTALL_OUT_OF_BAND). The separator is written on the live actor only to judge the
  guards, then the actor is rolled back (its own snapshot): composite probes (CONSOLIDATE_GUARD_PROBE),
  every other actor's held_out digest (CONSOLIDATE_GUARD_OTHERS), the installed held read right and
  ahead by D1 over all labels (INSTALL_NOT_CONFIRMED). A pass journals the row through the one door,
  whose effect writes the rows (F1: the row is appended before the weights; a crash after it replays
  whole). The door refuses a consolidate row on the live home and outside this method
  (CONSOLIDATE_ONE_TRANSACTION), and stamps `provenance` on an installed reader's solve row.
  `posed_port_report` lists `solved_installed` apart from `solved_learned`, and the `consolidate` counts.
- After the install the reader takes no teach (its count is at the cap: POSED_TEACH_CAP).
- Reds: tests/test_posed_sleep_install.py 28 pass. Related: 351 pass across the posed, gate 10, port, shared-admit, digest and alpha files; 1 pre-existing fail (form hash, already sent). One build fix to my own red, disclosed: red 11 compared
  `actor.snapshot()`, which holds the pool object by identity; it now compares `state_dict()`.
  Mutants (each restored after): others guard off fails red 3; confirm off fails red 11; stale check off
  fails red 6; split check off fails the split red.
- Not built here (owed to the dev gate and the amendment): the driver tallies (GROWTH >= 6/8, SHAM/BARE,
  L1/L3) counting SOLVED-INSTALLED apart by name; the sleep caller that runs `consolidate_posed` at a night
  (today it is called directly). The per-night budget counter is session-only.

````

## Z17. Section 14: the second dev-gate attempt

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md`, lines 213,230 (commit f9492207b).

````text
## 14. Dev-gate second attempt: the guard refused for its own copy; fixed (2026-12-08 ~00:10Z)

- The second attempt (8e11efe1) taught the fresh reader to its cap (3,200 teaches; epoch 400: 5/8 right,
  4/8 ahead, max |w| 4.0) and then `consolidate_posed` refused with CONSOLIDATE_GUARD_OTHERS after 49 s.
  Nothing was installed.
- Check (report-only, the same staged state at its start, no weights changed): with EVERY actor of the
  shared slice staged as codec copies, the records of c1d and ii.xor already differ from the live ones;
  with only P's copy staged, every record is equal. ii.xor's answer is planted by the dev fixture on the
  LIVE learner's identity (unit_source_recut `respond`), so a copy reads xor's real answer, and c1d
  composes from it. The refusal measured the copy, not the install.
- Fix: only the installing actor is staged (its install changes its reader weights and nothing else), and
  a null check first: the staged registry, unchanged, must read exactly as the live actors (held_out digests
  and composite probes), else `CONSOLIDATE_GUARD_UNSOUND`. New red for it; reds 3 and 4 now plant their
  change keyed on the staged reader holding the installed weights (they keyed on call counts, which the
  null check shifts). 35 reds pass.
- The second attempt's rows are kept for the record beside the third (attempt 2 refused, not read as a
  result of the install).

````

## Z18. Section 15: conditions answered before attempt 3 is read

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md`, lines 231,257 (commit f9492207b).

````text
## 15. A + B conditions on c9c86e92 (2026-12-08 00:05Z, relayed), answered before attempt 3 is read

- A (1), code: `consolidate_posed` builds `staged = {**live, P: copy}` and reads every other actor with
  `held_output_record(p, staged)`, which reads a composite's parts through `registry[part].read_held`
  on that staged registry, so a dependent of P reads the staged copy carrying the installed rows.
  `_g9_composite_probe(q, copies)` reads parts from `{**live, **copies}` the same way. GUARD_OTHERS is
  now judged before GUARD_PROBE (comment in brain.py), so the held_out red names the guard that fires.
- A (1), red `test_a_an_install_that_moves_a_dependent_composite_is_refused_by_the_others_guard`: a
  composite c1d over (ii.xor, ii.twin) on a private brain. The twin install is real (twin's held
  answers go GOAL GOAL GOAL GOAL -> GOAL GREET GREET GOAL). The composite's own held read is PLANTED as a
  join of its delivered part answers, because the fixture composite's unit reads nothing (its held_out
  did not move under the real install with the unit as built: found, disclosed). GUARD_OTHERS refuses;
  twin's weights, the source journal and c1d's held_out are unchanged. Mutant: reading others from the
  live registry instead of `staged` fails the red.
- A (2): owed row, a copy-invariant fixture plant. Until it lands, every guard result on this fixture
  carries the label "fixture plants by live identity".
- B HIGH (i), red `test_b_codec_copies_of_unplanted_really_taught_and_solved_actors_read_byte_equal`:
  on a port Brain, codec copies (`_g9_copy_slice`) of a really taught and solved ii.xor, a solved
  ii.twin and a solved composite read held_out byte-equal to the live actors, staged one at a time and
  all together. Nothing planted. So attempt 2's difference was the fixture's live-identity plant, not
  codec loss.
- 37 reds pass in tests/test_posed_sleep_install.py.
- A + B confirmed 809ff6745 (00:26-00:27Z, relayed). A: the dependent red proves routing, not a real
  composite's response; the owed copy-invariant fixture row also covers "a composite whose unit actually
  reads", so the guard is shown once on a computing composite. B: HIGH closed by (i); in the dev-gate
  record attempt 2's GUARD_OTHERS refusal is an instrument artefact (fixture plant on a copy, this
  section), listed as a stopped attempt with nothing read.
````

# Part 4: the reader thread (pull request 46)

## Z19. Block 50070 result: clause status of 2026-12-11

Source: `pull/46:docs/handoff/readout-encoding/T131-TAIL-FIX-BLOCK50070-RESULT-1210.md`, lines 118,122 (commit 33ca19cd0).

````text
## Clause status (2026-12-11, C and D, d0-6)

The clause "which means the old labels are overwritten" is **NOT SHOWN** until the d0-6 restricted read reports. Full-set
accuracy cannot separate old weights overwritten from old labels out-voted on shared lines. The rest of the signed wording
stands.
````

## Z20. Tail-fix design: dated line d0-6, the restricted old-label read, with its folds and build

Source: `pull/46:docs/handoff/readout-encoding/T131-TAIL-FIX-DESIGN-DRAFT-1206.md`, lines 375,445 (commit 33ca19cd0).

````text
## Dated line d0-6 DRAFT (2026-12-11; restricted read on spent seeds; for C and D; nothing built or run)

Source: an unsigned note from the engine design thread (claude/project-thread-6w8qr7 acef352f,
specs/022-unified-brain-arc/evidence/engine-design-review-1210/note-reader-thread-restricted-read-1210.md). It asks
whether the three-task loss is **old weights overwritten** or **old labels out-voted on shared lines**. Accuracy over the
full answer set cannot tell these apart.

- **Read (report-only, adopts nothing, changes no count or bar of block 50070):** at the end of the `three` cell, the
  same trained state is read once more with the argmax restricted (i) to the two old-label neurons (A, B) on taught A,
  taught B and held-out A items, and (ii) to the C/D neurons on C items.
- **Arms and seeds:** FkK64, F2 and E0 on `three`, and E0 on `inter`. Seeds: spent block 50070-50089, re-run with the
  same build plus the added read (the existing counts are not re-read). About 1 min per run, 80 runs in the cloud.
- **Bands (written before data; author's values, C and D may change them):** per arm, the mean restricted old-label
  accuracy on taught A and B.
  - At or above 0.90: "old weights still order the old items; the loss is out-voting by the new labels".
  - At or below 0.60: "old weights no longer order the old items (overwritten)".
  - Between: NOT RESOLVED.
  Null: the same restricted read on a fresh, untaught learner, which should give about 0.5.
- **Limit (stated in any result):** a restricted argmax is not the reader the brain uses. A high value shows the old
  weights still order the old items; it does not show a reader that keeps A and B.
- **Wording consequence:** at most this bears on the clause "which means the old labels are overwritten" in the signed
  50070 wording. A change needs C and D.
- The snapshot four-way read (design critic) and the analyst's reader arm Fc are not taken up here.

**d0-6 folds (2026-12-11 00:03Z; C and D both said yes, bands 0.90 / 0.60 kept, dated line required; union of their
conditions as relayed by the coordinator, folded before any data):**
- **Clause marked:** "which means the old labels are overwritten" in the signed 50070 wording is NOT SHOWN until this
  read reports. D concedes that the full four-way argmax cannot separate out-voted from overwritten.
- **Score:** balanced accuracy, with the argmax restricted to the A and B neurons, over taught A plus taught B items.
  Held-out A (restricted) is reported beside it, never pooled. The C/D-restricted read on C items is report-only.
- **Null:** the same restricted read on an untaught learner (same class, seed and width) on the same items. If the null's
  mean over seeds is not within 0.05 of 0.5, the read is VOID.
- **Positive anchor:** the same restricted read at the end of phase B, before C is taught. If an arm's anchor mean is
  below 0.90, that arm's end-of-cell read is NOT RESOLVED. E0 on `inter` is the positive control: its end read must be
  at least 0.90, else the whole read is VOID.
- **Per-seed counts:** seeds at or above 0.90, at or below 0.60, and between. A band verdict needs the mean in the band
  AND at least 16 of 20 seeds in it, else NOT RESOLVED. A value well below 0.5 (below 0.40) is reported as an inversion,
  within the overwritten band.
- **Reproduction (D's stricter rule):** where block 50070 holds a row for the same arm and cell (FkK64 `three` only), the
  re-run must reproduce that seed's full-set counts exactly: a_before, a_after_b, b_after_b, a_after_3, b_after_3,
  t3_acc, t3_bal and held-out A before and after. A seed that does not is named "not reproduced" and dropped from the
  banded read. If more than 2 of the 20 do not reproduce, the read is VOID. F2 and E0 on `three` and E0 on `inter` were
  not run on 50070, so they have no row to reproduce; their full-set counts are reported as new.
- **Read twice:** the end-of-cell restricted read is taken twice, and the two must be identical, which shows that the
  added read does not change learner state. A difference makes the read VOID.
- **Seeds:** 50070-50089 are SPENT (the FkK64 block, read and signed). This is a dev look on spent seeds. Platform
  (D, 00:08Z): each seed runs where it was counted. 50070-50075 run in the cloud (foreground waits) and 50076-50089
  run on Luan's PC queue.
- **Limit (kept in any result):** a restricted argmax is not the reader the brain uses. A high value shows that the old
  weights still order the old items; it does not show a reader that keeps A and B.

**d0-6 build (2026-12-11; nothing run on spent seeds yet):** t131-tail-fix/tail_fix_r.py.txt = the 50070 build
(tail_fix_k.py.txt, sha256 f573fa2a) plus the restricted read only, switched on by `T131_RESTRICT=1` (sha256 1d8d2191).
Fields: r_anchor_old_bal and r_anchor_ho_a (end of phase B), r_old_bal and r_old_bal_again (end of cell, read twice),
r_ho_a, r_cd_bal (C/D-restricted on C items), r_null_old_bal (untaught learner of the same class, seed and width).
`inter` rows carry the end-of-cell fields. Disclosed smoke on seed 7300 (outside every block): FkK64 `three` with and
without the switch gives identical full-set counts, the two end reads are identical, and E0 `inter` runs with the
fields. No restricted value was read for this line. Jobs: FkK64, F2 and E0 `three` and E0 `inter` on 50070-50089
(80 runs, cloud).

**d0-6 build additions (2026-12-11 00:08Z; C and D confirmed the build at e4365f17 with three additions, as relayed):**
- **Platform:** as in the Seeds line above.
- **Ties and zero spikes:** every read (null, anchor, end, held-out, C/D) also reports `<name>_ties`, the fraction of
  items whose restricted maximum is shared by more than one neuron (rread breaks ties to A, so an all-tie learner scores
  0.5 balanced by construction), and `<name>_zero`, the number of refused zero-spike percepts. If the null's tie
  fraction is above 0.5, the null is reported as "uninformative (ties)", not as a pass. An end-of-cell value of about 0.5
  with mostly ties reads as overwritten (collapsed) and is reported with its tie fraction.
- **Smoke on every arm (seed 7300, outside every block):** FkK64, F2 and E0 on `three` and E0 on `inter`, with and
  without `T131_RESTRICT=1`. Every full-set field is identical between the two, and the end read taken twice is
  identical (value and ties) in each. No restricted value was looked at. New build sha256 c52ea75b.
- Bands and verdict rules unchanged.
````

## Z21. Reader row: confirmatory result, head and the signed reading

Source: `pull/46:docs/handoff/readout-encoding/T131-CONFIRMATORY-RESULT-1205.md`, lines 1,28 (commit 33ca19cd0).

````text
# T131 readout-encoding row: confirmatory primary, result of the one reading (2026-12-05)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. Fixture pools and fixture seeds. Nothing is
adopted by this note, and any live use of a new readout encoding is Luan's own yes. Wording beyond the pre-written claim is
the reviewers' signed sentence below.

- Text: T131-CONFIRMATORY-PREREG-DRAFT-1205.md frozen at b34a8360 (file sha256 9113be52...). Dated pre-data lines in
  CONTEST-ERRATA-1205.md (balance check, the look and its rule, fixes at c5b1a25e).
- Look on the 34 exposed seeds (table at 759f28e5, t131-look/look_table.json): shuffled E.S1 and R SOUND on all 16
  intervals, confirmed by C and D. By the written rule the block ran as frozen.
- Seeds 48753-49072 (SEEDS.md line 100), one process each, 3 at a time, all 320 exit 0, about 13 minutes. No crash
  (320 attempt markers, 320 results). The read ran once, after every seed process had exited.
- Runner hash in all 320 files: 124b03a6c0a9184be497acdb9413d3484b7f114efe96b4a5a934a371cc87420f = the pin
  (CONF-RUNNER-PIN). Reader hash: 2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373 = the pin.
- No presentation was refused. Files: t131-conf/conf_seed_<seed>.json and t131-conf/conf_reading.json.

## Reviewers' signed reading (C and D, 2026-12-05; this is the wording that stands)

> On 320 pre-registered seeds (48753-49072, one read), the event-code reader E.S1 shows no loss larger than 0.05
> against the incumbent reader R on all eight problems, taught-item accuracy for five and held-out accuracy for three;
> every one-sided 95% lower bound is at least +0.13. Fixture pools of 256 lines only. This is a no-loss read, not a
> benefit claim. R solved c1d on 0 of 320 seeds, so the c1d comparison is against a reader that fails it. On the four
> i.* problems E.S1 is at ceiling on every seed, so those four legs could only show a loss. No live use and no width
> above 256 is licensed.

Where the read had teeth (reviewer C's counts, re-counted from the 320 seed files): E.S1 is below 1.000 on c1d on
240 seeds, aii 54, ac1d 18, PD-P1 4 (none on the four i.* problems). E.S1 is below R on 3 seeds on PD-P1, 3 on c1d
and 2 on ac1d (none elsewhere).
````

## Z22. tasks.md on the reader branch: task T131

Source: `pull/46:specs/022-unified-brain-arc/tasks.md`, lines 269,269 (commit 33ca19cd0).

````text
- [ ] T131 [RE] 2026-12-05 Readout encoding row: how pool-fed learners read the reservoir (reviewers C and D, two rounds; design note and frozen dev contest text under docs/handoff/readout-encoding/, contest text frozen at 91bf5b8b). The event-code reader `readout/event_code.py` is a contest arm with no live caller; its dormancy exemption expires with this row and by date 2026-12-31. Ticked only when the contest has been read and the row's decision recorded (adopt with a pre-registered confirmatory reading and Luan's own yes for any live use, or delete the module).
````

# Part 5: G5 and G2 on their owners' branches

## Z23. G5 amendment AMD-1: what is owed on the live posed path, and the three owner-approved conditions

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 2505,2535 (commit 59fdf84de).

````text
**Owed on the live posed path (reviewer A, note 2; not settled by AMD-1).** The Brain-owned posed reader
(`readout/posed_problem.py`) still builds its own factory copy through `g5_part_d_cells._Drive`, a separate
pool on a production path. Luan's ruling of 2026-12-05 sets what is owed there: read a per-episode copy of
`brain.reservoir`, never the live pool, after measuring keep-state versus reset. This is row F32 with the
steps 6-8 thread. It is named here so it is not lost when AMD-1 freezes. AMD-1's claim (C2) never covers
that path.

**Three conditions from the research-and-debate round, APPROVED by the owner (see the ruling above).** They
bind every D1 read under AMD-1:
- **C1 (expiry on growth into the pool).** A D1 result read under AMD-1 holds only until growth into the pool
  (T117a) lands on main. After that, the result is re-read on the grown pool under its own dated amendment.
  It is not carried forward as-is.
  The trigger cannot be missed (reviewer B, low note): every persisted D1 record carries a fixed `expires`
  field in its provenance ("when growth into the pool (T117a) lands on main ..."). The D1 result template
  must carry the same field, and it is checked the way P8's NULL-RECORD expiry is checked, so a later claim
  citing an expired result fails until the result is re-read.
  Mechanical hook (reviewer A, note 1): `g5_part_d_campaign.record_citable(path)` re-hashes every bound
  source and refuses citation of a persisted D1 record if any differs from what the record captured. Growth
  into the pool changes `recurrent_pool.py` or the brain factory, so T117a's landing expires every earlier
  record. Any other bound change does too, which errs toward refusing (tests/test_g5_part_d_campaign.py pins
  it). Named owner: the integrator who lands T117a on main checks C1 at that merge and opens the re-read
  amendment. The result template carrying `expires` is owed with the D1 result, and it does not block
  appending AMD-1.
- **C2 (the claim, named exactly).** The licensed claim is "readouts on pools from the brain's factory at
  seeds 11410-11425". Any wording that drops "from the brain's factory" or names the live brain instance
  exceeds the claim.
- **C3 (the seed the caller passes in).** In the D1 campaign the caller's seed is bound twice. Admission
  accepts only the registered cohort and reserve (11410-11417 / 11418-11425) once a binding exists. The
  behavioural pin (draft AMD-3, in g5-d1-amendments-DRAFT-1205.md) fixes each of those seeds' factory draws, so a different seed, or a changed seed
  offset, refuses. Outside the campaign, the Brain-owned posed reader passes its own seed to the same
  `_Drive`, and that seed is UNBOUND by this amendment. This is disclosed, and it is not covered by C2's claim.
````

## Z24. G5 amendment AMD-5, head: the confirmatory hold and the dev pause

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 2616,2629 (commit 59fdf84de).

````text
## DATED PRE-DATA AMENDMENT 2026-12-05 (AMD-5): the label arms' reader limit, the D1 confirmatory hold and the dev pause

Appended 2026-12-05 by the G5 build session, as an append-only addition. Every byte above this heading is
unchanged (zero-removed-lines: the previous file is an exact byte prefix of this one). It adds an instrument-limit
line to every D1 record, holds the D1 confirmatory block and pauses dev runs; it changes no reader, arm or threshold.
- **Authority.** This amendment stands on both reviewers' confirmation: cloud reviewers A and B both CONFIRMED it
  (pre-data, reviewer-level) at 5982fc53 on branch `claude/project-thread-2qdymg`, with the text fixes folded here.
  It is appended under Luan's standing approval of 2026-12-05 08:47Z for amendments that have been through both
  reviewers. The draft and its review record are in g5-d1-amendments-DRAFT-1205.md in this directory.
- **The finding it rests on.** Reviewers C and D, PR 33 branch `claude/project-thread-mk8trc`,
  `docs/handoff/phase-b/widening/RESULT-1205.md` at cd4a1ec5: the rank-coded learner that reads the reservoir gets
  binary features (one tick of `pool.percept`), so its rank code is almost all ties broken by index; 12-13 lines carry
  95% of the drive after teaching at 256, 1,024 and 2,048 inputs alike.

````

## Z25. G2 section 6, head: the reuse problem and its twin, registered in words

Source: `pull/19:specs/022-unified-brain-arc/evidence/g2-taught-problems.md`, lines 776,791 (commit 5fa64d47e).

````text
## 6. Dated PRE-DATA registration, 2026-12-05: the reuse problem `r.oak` and its twin `r.twin`

Nothing above this heading is changed. Nothing here has been run on a learner. This section registers two problems
in words only. They are NOT in `PROBLEMS` yet: entering them moves the 39-word count, the free-bucket list and the
golden digest, so the code registration needs its own dated line with the new pins, before any gate run. Neither id
may be a generated id (`gen.*`).

Shape decided by reviewers A and B (two rounds, both signed; relayed by the coordinator 2026-12-05 17:40Z, corrected
17:41Z). Losing positions: xor with a single shared-word twin and no fallback (A, round 1); no new xor at all and
borrow-only (B, round 1).

**6.1 What it is for.** A learner that holds `i.S0C0` (label = p, deciding words `oak` 21 / `elm` 23) is given a new
problem in which those same two words decide the label together with a second slot. The question a reuse plan may
ask of it: does holding `i.S0C0` change how the new problem is solved, and what does solving it cost the held
problem. This section registers the problem, its gate and its controls. It reads no result.

````

# Part 6: the stale pointers, corrected by another thread (pull request 66)

## Z26. Plan row G3: the dated answer note

Source: `pull/66:specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`, lines 1862,1869 (commit 4e11567cd).

````text
    determinism red at the new N and waits for the owner to ratify a growth target inside the reservoir (POLICIES
    P4d; the enforcement table's growth-coverage row).
    [ANSWERED, dated 2026-12-11: the owner target is given by evidence/g3-growth-loop.md's DATED ADDENDUM
    2026-10-29 (owner: "Grow steadily to build new neurons to eventually gain cognition and consciousness";
    reading: reservoir growth is not capped at any N) and again by Luan 2026-12-10 21:03Z: "The reservoir may
    grow past its current 256 units when new neurons join it". The determinism red applies at EVERY tested N (C15).]
    Still owed: the fed-unit-joins-the-reservoir build; the second hard N = 256 in reservoir/recurrent_pool.py
    _encoder_shaped (addendum's last line), if not yet removed; and the determinism red at each measured N (257, 512).
````

## Z27. POLICIES enforcement table: the growth-coverage row

Source: `pull/66:docs/POLICIES.md`, lines 51,51 (commit 4e11567cd).

````text
| *(spec instrument, invention row 7)* growth coverage counted before any rule lands. *DATED 2026-09-25 (P4d, owner decision C; vocabulary = a session call, 2026-09-05 authorization):* sixteen `REGION_COORDS` names LABEL a grown neuron's map position; only the ten owner-ratified growable names (2026-08-19) pass; SCAFFOLD names, neuromodulation, or map-indistinct positions are refused; growth INTO reservoir: owner target = steady growth, no ceiling (launcher's reading of the owner's words, g3-growth-loop.md DATED ADDENDUM 2026-10-29; Luan 2026-12-10 21:03Z: may grow past 256); paced per problem by the P4d budget, which pauses growth and is not a ceiling | `gates/growth_coverage_gate.py` (`--assert`/`--self-check`, `lint` CI job). Coverage red REPORTED each run; asserted: identity-pinned ratchet, scaffold/undeclared refusals, unresolved-site reds. Green never means adequate coverage | — |
````

# Part 7: records on `origin/main` that the design had not quoted

## Z28. G4: the T3 campaign record, whole

Source: `origin/main:specs/022-unified-brain-arc/evidence/g4-wiring-prior.md`, lines 663,690 (commit 6380fd807).

````text
## RECORD 2026-10-07 -- T3 campaign (P2): planted stage holds, H01 reads RED-exp, K = mixture

Head at run: `447aad42` (worktree `claude/g4`, clean); record commit `tools/g4_t3_campaign.json` = `cbd8ce14`. Artifact sha256
`a1d0491a...0549` verified before both runs. Both runs build no Brain; `brain_lake.bin` 3318607701 bytes, mtime 2026-09-27 01:19:19,
unchanged before and after each. Written after the run; no frozen passage is edited.

- **1b, the planted stage** (2.14 A5-A6, A8 whitelist: positions, layer bands, degree marginals; no H01 edge read):
  `h01_distance_kernel planted --artifact data/h01/h01_c3_graph.npz --out planted.json`, 2995.7 s, rc 0, `all_rows_hold` True,
  `region_valid` True (the 2026-10-04 polar-angle blocks), `bands_sha256` `82b894cf...2a32`, file sha256 `9f27f1d1...b82f`
  (the lead reproduced it). Every row read its A6 expectation: flat validation RED_FLAT; G100, G50, G200, G400 and degree-corrected
  G100 PASS "favours the Gaussian" K = G; E100, E50, E200, E400 and degree-corrected E100 RED-exp K = E; mixture K = mixture
  (RED-exp, upgraded from E). Planted G100 sigma fitted 99.52-100.34 um on 10120-10127 (inside [90, 110]). The reserve block
  10600-10703 was not used.
- **1c, the H01 reading** (confirmatory partition seeds 10100-10107, read once): `h01_distance_kernel h01 --artifact ...
  --planted planted.json --out h01.json`, 103.0 s, rc 0, file sha256 `ed268766...80e0`. **T3 reads RED-exp (K = mixture,
  upgraded from the exponential, a = +1).** Every contrast (G-flat, E-flat, mix-flat, E-G, mix-E, mix-G) is state +1 on the neuron
  folds, the z-interior, the region aggregate and each of the four region blocks; C = {G, E, mixture}. Neuron-fold mean E-G =
  39,180 nats (0.311 nats per edge instance against the planted discrimination 0.072), mix-E 7,535 (0.060 against 0.097). No
  resolution flag raised. As 2.5 discloses, the neuron-fold t's measure partition stability only; the region-block agreement is
  the second instrument and it agrees.
- **Width (2.8):** fitted once on all 202,052,010 eligible pairs and 70,001 edges, non-degenerate: mixture sigma 42.757 um,
  lambda 104.266 um (40-fold range 40.54-106.82); refit by `verify_width_record` reproduces it to 1e-6 (2.11 (f)), run 2026-10-07.
  This is the 3-D soma-distance width, not the attachment rule's tangential width (Part B refits).
- **What it licenses and does not (2.1, 2.10):** on the c3 graph as released, the exponential beats the Gaussian on held-out
  neurons, regions and the z-interior, and a Gaussian-core mixture beats both. Under the owner's item 7 the literal clause reads
  RED-exp: the Gaussian is deleted as the attachment rule's kernel FORM, the mixture is adopted, the owner is told (Q2). Observed
  kernel = anatomy times reconstruction completeness (2.1), not separated here. Part B, B2 and C stay gated by A13 (T3 READ,
  K != none: met).
````

## Z29. README: the deciding path

Source: `origin/main:README.md`, lines 81,105 (commit 6380fd807).

````text
## The deciding path

The engine is judged by a fixed order of experiments, each pre-registered before its data, with the
last one deciding:

1. **Reservoir on the default path (D14).** The brain's default tick drives the reservoir, shown by an
   exact tick count and a restart test.
2. **Raw-frame input (CI-IN).** A fixed 700-channel frame source on a dedicated brain, an owner-ruled
   change that also versions the lake's percept encoding.
3. **A new carried-versus-settled test**, placed after CI-IN, on the CI-IN frame stream, pre-registered, with a history
   check and an impulse-response known positive. The earlier result on this question was a null on a
   stream with no usable history.
4. **Class-incremental learning, first run (CI1).** Twenty spoken-digit classes in ten two-class
   tasks, development split only; this run uses the default grower alone as the forgetting and
   rehearsal baseline, and it makes no claim.
5. **Task-scoped buffer (CI0).** The grower learns from the current task only, with frozen past
   columns; this makes the claim arm rehearsal-free.
6. **CI1 claim arm, against the equal-size replay baseline.** Pass only if the engine keeps at least half of replay's gain over the
   forgetting floor.
7. **Remaining engine parts**, in plan order.
8. **The full-engine test (G9), last**, with every arm paired.

A pass at step 6 would license one sentence about one task under one protocol. It would not license a
statement about general capability.

````

The next block is from a branch, placed here because it changes how the T103 line on `main` is read.

## Z30. tasks.md on the R2 thread's branch: task T103, ticked

Source: `pull/55:specs/022-unified-brain-arc/tasks.md`, lines 232,232 (commit 815445e0e).

````text
- [x] T103 [R2] Hydrate bounded sleep replay from typed lake records through the incumbent interaction/plasticity learner (FR-038/SC-016): stable event identity, chronological boundaries, source/version/outcome eligibility, no fabricated legacy fields, idempotent queue restore, persisted RNG/cursor/watermark/local learner state and migration/retention dispositions. R-R2 fresh-process/no-new-turn replay and update equality, omitted-state/duplicate/sequence/leakage refusals; coordinate the carrier inventory with T093. *DATED 2026-12-07: T103 MET, cloud platform (P1-P3, 24 seeds), done (cloud key, same platform); not a live-brain claim, which needs the machine counted run. Reading: evidence/r2-dev-1206/T103-READING-CLOUD-1207.md. Owed beside it, not blockers: machine counted run before any live-brain claim; prototype-recruitment journaling before the first live restart; seed-15000 cross-platform divergence row (DATED 2026-12-07 23:15Z: refit not implicated, trace f3bedaee; sources = libm exp + perception tier; the counted blocks ran the synthetic stdlib perception tier); driver --read label fix (done).*
````

# Part 8: two more newer versions, found by the second pass (19:24 CST)

The pack's whole-file copy of this record ends before the section below. The G3 landing branch adds it.

## Z31. G3 learnability look: the planted resume check, run 2026-12-10

Source: `origin/claude/land-g3-main-1210:specs/022-unified-brain-arc/evidence/g3-learnability-look-1208.md`, lines 560,567 (commit 2d709726d).

````text
### Planted resume check of the IGNORECASE mask (A's ask, 2026-12-10)

Spent seed 50206, arm FILTERED, driver 253695ed4, scratch dir `out-resume-check`. The job was killed after
27 rows (planted yield), then rerun with the same command. It **resumed at `teach:25` with no VOID-RESUME**,
which means every replayed step's digest matched, the bind included (the step that refused all six dev-check
resumes on 4ff56ffac). The finished result equals the dev-check reference for 50206 in every field except
timings, `resumed_at`, and the reference's own `void_resume` note: SOLVED-HELD, LEARNED, solved at 50. The mask fix
is verified on one real resume. That supports, without proving, the uppercase-hex cause of the earlier VOIDs.
````

## Z32. G6: the dated binding note of 2026-12-06 (judged reads are cold reads)

Source: `pull/24:specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md`, lines 1140,1173 (commit 83392dc3a).

````text
## DATED PRE-DATA BINDING NOTE 2026-12-06 (ruling X: the mask search's judged reads are COLD; no deciding data read)

Ruling H (reviewers A and B, PR 48, merged into PR 23 at b79cb56f) makes every judged read on a posed
problem a COLD read: the return port's arrivals are cleared for the read and restored after, and the
read carries `"read_v": 2`. Ruling X (reviewers A and B, relayed 2026-12-06 04:02Z) applies it to this
instrument: `instruments/joint_mask_search.py`'s `SolvedMaskProblem` sent its masked reads to
`PosedActor._effect` without `read_v`, so they ran with the pre-H carried semantics outside the live door.

- **Binding from this note on:** `SolvedMaskProblem.evaluate`'s validation reads (they choose the mask,
  A3) and `SolvedMaskProblem.judge`'s future reads (the frozen winner's one judgment, A14) are cold
  reads, `read_v` 2 (`_judged_read`). Masked teach events stay CARRIED by design (`_teach`): return
  arrivals continue from one taught episode into the next, as on the live path. The search's
  selection rule, budget (A13), retention reads and judgment order are unchanged.
- The same applies to G6's own posed binding (`instruments/g6_posed_binding.py::_read`, the masked
  validation and old-task reads on STAGED copies, a PR 24 module): read_v 2, cold. Its one teach call
  (`PosedReader.refit`, the per-mask teaching pass) stays carried.
- Each door call now passes a dict literal that names its op, so G3's door census
  (`tests/test_g9_posed_actor.py`, `_DOOR_FLAGS_KNOWN`) finds 0 flags in this file where it pinned 4
  (the 4 were the carrier's one `actor._effect(value, ...)` and its three `self._effect(...)` callers,
  the teach call included).
- **Recorded results through the old reads: none.** Searched every tracked record on this branch and on
  PR 23 at b79cb56f (specs/**, docs/**, tools/**): no GAP7 or G6 run of `SolvedMaskProblem` on a brain
  is recorded. Its only uses are tests on constructed fixtures (tests/test_joint_mask_search.py,
  test_g9live_*, test_fcc_e2b_pieces, test_g9_growth_adapter, test_g9_retention_sets,
  test_canonical_adapter_ready). G6 part (b) has no deciding run (no solved posed population exists),
  and part (a)'s dev reads use `sleep_pruner_census`, which makes no posed read. So nothing is
  re-labelled "validation reads carried, pre-H", and reviewer B's one replay has no recorded result to
  replay. If a recorded result is found later, it keeps that label and gets the replay then.
- Test-only switch, not an instrument change: `tests/test_g6_posed_binding.py`'s arm test now builds
  its non-brain actor with the `RSTDP_D` arm instead of `RSTDP_BYPASS`, because PR 23's bind refuses any
  arm not used in production. The binding's own rule is unchanged: it binds the `RSTDP_BRAIN` arm only
  and refuses every other arm, `RSTDP_D` included (the test's assertion).
- Stacking: needs H's `posed_problem` (`read_v` is refused before it), so PR 24's branch merges PR 23
  at b79cb56f. Disclosed on the PR.
````

# Part 9: records found by searching for the design's own "no record found" statements (19:29 CST)

Draft d2.1 said that no record re-read the recurrence labels, and that the keep-state against reset read was "Not run,
as far as this thread read". Both statements were wrong. The records below are on the join branch and on the steps 6 to
8 thread's branch (pull request 48, head ae2306a69, fetched 19:29). They are new files, which the sweep cannot see.
Its row P11 also called the return path "Unbuilt" without mentioning two records: a class named `GrownReturnPort` is on
`main` (block Z39), and a record on pull request 48 decides the episode-boundary rule of "the return port" on the posed
path (block Z38). Whether that port is the plan's connection 6 is not this thread's to say.

## Z33. Answers re-read: result, stages 1 and 2, signed by C and D on 2026-12-06, whole file

Source: `pull/31:docs/handoff/answers-reread/RESULT-1205.md`, lines 1,72 (commit e8739c2e5).

````text
# Answers re-read: result (stage 1), 2026-12-06

Text: `docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md` (confirmed by C+D, folds at
bdf220d9 / 0b834215 / fa499eb3). Run under the C+D GO at PR 48 `9ca30081` (src tree `8d7c3636`, the
pinned READER_SRC). UNCERTIFIED draft branch; nothing here touches the live brain.

## What ran

- Driver/reader: detached checkout of PR 48 at `9ca30081`, `docs/handoff/read-length-reset/`
  (sha256 drive.py `98fdbd57...0805`, read.py `ff876037...1b53`, reach_run.py `c9b7a4ad...3f73`,
  checked before launch and again before the read).
- Brain seeds 48745-48752 (SEEDS.md line 98), learner seeds 0-3, 11 problems, stage 1 = four cells
  R1/R2/K1/K2 on every unit plus ENC0 on learner seed 0: 187 unit files per seed, 1,496 in all.
  0 error rows; 0 void units; 0 void seeds; not_bound 0.
- Wall time 2026-12-05 20:30Z to 2026-12-06 14:30Z, four seeds at a time on 4 cloud cores
  (about 1 min per unit on one-turn ii.*/aii, about 5 min on c1d/ac1d).
- Harness cuts: every cut and its single re-run is in `CUTS.md` (environment restarts, idle stops and the
  6,900 s launch cap kept under the cloud's 2 h limit). No unit was cut twice, so no unit is void.
- Disclosure (C+D 23:00Z): unit-level solve/epoch counts (counts only, no answer rows) were seen mid-run
  at 22:59Z, before the read. Nothing changed because of them: same seeds, same code, same order.

## Read (`python read.py /tmp/rl/out --stage1`, output verbatim in `READ-STAGE1-OUTPUT.json`)

Answers (this text's labels, per problem):

| problem | counted cells | brain seeds with a counted cell | NEG rate | label |
|---|---|---|---|---|
| ii.xor, aii, c1d, i.S0C0, i.S0C1, i.S1C1, U, U_S | 0 | 0 | - | answers NOT READ |
| ii.twin | 1 | 1 (48749) | 0.0 | answers NOT READ |
| ac1d | 7 | 2 (48750: 4, 48752: 3) | 0.0 | answers NOT READ |
| i.S1C0 | 8 | 2 (48748: 4, 48749: 4) | 1.0 | answers NOT READ |

Every problem is **answers NOT READ** (the text needs 8 counted cells from at least 4 brain seeds; no
problem has more than 2 seeds). The rates are reported only and count toward nothing.
One-turn **HELD BY STRUCTURE stands** on all five (ii.xor, ii.twin, aii, c1d, ac1d).

So REACH_CENSUS["answers"] takes no problem, no posed held read counts as judged, and joins stay off the
live brain, as the text says for this outcome.

The same output carries the read-length text's labels (PR 48, the steps 6-8 thread's text, not this
one's): enc0_vs_r1 CANDIDATE HARM (0 gain / 5 loss / 83 ties); read_length one-turn K1 and K2 CANDIDATE
HARM, one-turn R2 MIXED, three-turn K1 "MIXED (2 brain seeds)", three-turn K2 and R2 MIXED. Copied as
printed; that text's owner reads them.

## Stage 2

The reader printed `stage2_only: ["K1", "K2"]`. Stage 2 (cause suffix only, same seeds, no new label:
taught zeroed twins and order-shuffled carried reruns) ran as
`drive.py run <seed> /tmp/rl/out --stage 2 --only K1,K2` from 2026-12-06 14:29:49Z (first launch; an
earlier line here said 14:35Z) to 2026-12-07 05:56Z: 176 units per seed, 1,408 in all, 0 error rows,
same pinned checkout and hashes. Every cap cut and its single re-run is in `CUTS.md`; no unit was cut
twice, so no unit is void.

Second read (`python read.py /tmp/rl/out`, all 2,904 files, output verbatim in
`READ-FULL-OUTPUT.json`): identical to the stage-1 output except `stage2_units: 1408`. The answers block
is byte-identical, so every label above stands. read.py tabulates no stage-2 cause table; the stage-2
records are here for the read-length text's owner (PR 48).

## Files

- `READ-STAGE1-OUTPUT.json`: reader output, verbatim.
- `stage1-records.tar.gz`: the 1,496 stage-1 unit files (sha256 `45eaf1c9...3ada`).
- `stage2-records.tar.gz`: the 1,408 stage-2 unit files (sha256 `e29473ec...a8ed`).
- `READ-FULL-OUTPUT.json`: second read over both stages, verbatim.
- `CUTS.md`: the cut log.

## Signed (C+D, 2026-12-06 14:34Z)

C and D each re-ran `read.py --stage1` at `9ca30081` and got output identical to
`READ-STAGE1-OUTPUT.json` (their check ran with NORD_ALLOW_GIL=1, read-only; disclose if cited). Labels
stand: all 11 problems answers NOT READ; HELD BY STRUCTURE on all five one-turn problems; REACH_CENSUS
answers takes nothing; joins stay off. D: no later text may cite the NEG rates above as a direction.
````

## Z34. Carried against reset on a per-episode fork (the F32 probe): registered rule and addenda, whole file

Source: `pull/48:specs/022-unified-brain-arc/evidence/f32-carried-vs-reset-probe.md`, lines 1,69 (commit ae2306a69).

````text
# F32 carried-vs-reset probe: the registered rule and its addenda (moved verbatim from the script header)

> **F32 scope (2026-12-06, A+B):** every F32 claim in this record holds for the POOL only. The return port's afferents carry across taught episodes today (pin d2d80eef); the boundary rule is owed (design row RETURN-EPISODE-BOUNDARY in docs/handoff/BATTERY-OWED-f32.md).

The probe script `research/f32_carried_vs_reset_probe.py` was a one-off measurement in an ungoverned zone
(`tools/p4c_ratchet.py --assert` read research 25 > baseline 24 on it), so it is retired from the tree. Its
header, which is the registered rule, is kept below byte for byte. The script as run is recoverable with
`git show df560b87:research/f32_carried_vs_reset_probe.py`. Logs: `f32-carried-vs-reset-1205.log` (first
run) and `f32-addendum1-dev-seeds-1205.log` (addendum 1), both in this directory.

```text
F32 measure-first probe (owner ruling 2026-12-05 04:56Z, item 3): on a per-episode
copy.deepcopy(brain.reservoir) fork, does the posed reader do better when the fork KEEPS the brain's
live ongoing state (CARRIED) or resets it first (RESET)? Exploratory, one run, nothing frozen.

REGISTERED BEFORE THE FIRST RUN (this header is the rule; it is not edited after data):
- Live pool: make_reservoir(seed), the brain's own factory. Between posed episodes it receives
  K_WAKE wake percepts (uniform [0,1) N_IN vectors from rng(seed)), standing in for the live tick.
- Arms (each episode, teach and held-out alike, walked by the same per-turn pool_features):
    RESET   fork = deepcopy(live); fork.reset_carriers(); walk.   (today's semantics on THE pool)
    CARRIED fork = deepcopy(live); walk (no reset).
- Outcome: RSTDP_D held-out accuracy (g5_part_d_cells._run_label_arm, unchanged), per (seed, cell).
- Decision: CARRIED is preferred only if its paired mean accuracy gain over RESET across all
  (seed, cell) pairs exceeds 2 standard errors of the paired difference. Otherwise RESET is built
  (it also needs no event-time state recorded for replay).
- Controls, each must hold or the run is VOID:
    C1 twin: a second CARRIED run from the same seed reproduces every feature bit for bit.
    C2 live untouched: after all forked episodes, the live pool's fingerprint equals a twin live pool
       that received only the wake percepts.
    C3 red (reachable): driving the live pool itself for one episode changes its fingerprint vs C2's twin.
    C4 ungrown identity: a RESET fork's features equal a fresh make_reservoir(seed) reset copy's.
Run: PYTHONPATH=src python research/f32_carried_vs_reset_probe.py

ADDENDUM 1, 2026-12-05 08:55Z, REGISTERED BEFORE ITS RUN (nothing above is edited; the first run is
reproducible at commit a292a585 and its log is evidence/f32-carried-vs-reset-1205.log):
- DISCLOSURE (reviewer C): the first run's seeds 9100-9105 lie inside G3's CONFIRMATORY_SEEDS
  (9100-9107, instruments/growth_campaign.py), a block that is "read once". Exposed at those seeds:
  the Part D cells' teach and future episodes, and RSTDP_D held-out accuracy on reset and carried
  forks of make_reservoir(seed). No G3 arm ran, no unit was grown and no R(arm, s) was computed.
  The first run's DECISION is not relied on; whether G3 re-claims its block is G3's own amendment.
- The first run recomputed with the SEED as the unit (reviewer B; exposed data, used only to size
  this rerun): d_s = mean over the 5 cells of (carried - reset); n 6, mean -0.1156, SD 0.0694,
  SE 0.0283, 2SE 0.0566.
- RERUN on DEV seeds 9060-9070 (growth_campaign.DEV_SEEDS, "exposed: design measurements"). S = 11
  from that measured SD: one-sided .05, power .8, for HALF the first run's effect (0.058; d 0.83).
- UNIT: the seed. CARRIED only if mean_s(d_s) > 2 SE over seeds; otherwise RESET. The
  (seed, cell)-pair figure is printed for reference and decides nothing.
- THIRD ARM, FACTORY (the P2 A/B owed before the posed-door factory pool retires): pd_pool(seed,
  "carry"), reset_carriers() before each episode, walked by the same _walk. e_s = mean over cells of
  (reset fork - factory). The retirement proceeds unless mean_s(e_s) < -2 SE over seeds (the fork of
  THE reservoir is worse); then nothing retires and the figure goes to the coordinator. Both pools
  are make_pool("lsm", PD_POOL_CONFIG, <recording seed>, "carried", window=0); only the recording
  seed differs, so no systematic difference is expected and equality of means is not claimed.
- C5 (else VOID): FACTORY's features through _walk equal pdc._path(seed, "carry", ...) bit for bit.
- Printed, no rule (reviewer A's scale point): copy.deepcopy(pool) seconds at this pool size.

ADDENDUM 2, 2026-12-05, WRITTEN AFTER ADDENDUM 1's RUN (a result note; nothing above is edited; the log is
evidence/f32-addendum1-dev-seeds-1205.log, commit dc3d7394):
- DECISION RESET. By seed, n 11: mean(carried - reset) -0.1205, SE 0.0210, 2SE 0.0421. No control voided
  (C1-C5). It agrees with the first run (exposed seeds 9100-9105: -0.1156, SE 0.0283).
- SCOPE: an ungrown pool, and ten uniform random percepts between episodes standing in for live state.
  RESET is decided for that case only; a grown pool and the real tick's percepts are not read here.
- RETIREMENT A/B. By seed, n 11: mean(fork - factory) -0.0227, SE 0.0434, 2SE 0.0867. The registered rule
  (stop only below -2 SE) reads PROCEED. That is "no regression shown", a DESCRIPTIVE reading: the interval
  -0.1094 to +0.0640 spans -0.05, so against a 0.05 margin it is INCONCLUSIVE, and "no worse" is not
  claimed (reviewers C and D). dc3d7394's subject line overstated it. The retirement (760d40c8) rests on
  the structural argument and the identical-input mechanism A/B in that commit, not on this figure.
- deepcopy(pool) at N=256: 0.00315 s.
```
````

## Z35. Read length by reset: head, the r4 correction, the two conditions, the question, the neighbouring rows

Source: `pull/48:docs/handoff/READ-LENGTH-RESET-PREDATA-DRAFT-1205.md`, lines 1,72 (commit ae2306a69).

````text
# Read length by reset on a posed reader's solving: pre-data text (2026-12-05, DRAFT r6)

> **F32 scope (2026-12-06, A+B):** every F32 claim in this record holds for the POOL only. The return port's afferents carry across taught episodes today (pin d2d80eef); the boundary rule is owed (design row RETURN-EPISODE-BOUNDARY in docs/handoff/BATTERY-OWED-f32.md).

UNCERTIFIED DRAFT on draft PR 48, not to merge. Asked by the coordinator 19:32Z for reviewers C and D,
with C's two conditions of 19:33Z. r2 folds the C+D challenge relayed 19:43Z. Nothing here has been
run on a claimed seed. One blank is filled later: `<READER>` (the posed code commit the T4 re-cut
read names). Seeds: **48745-48752** (SEEDS.md line 98, shared with the answers re-read, one read,
no reserve, PENDING-REVIEW; board 98 lines, sha256
4faf907f0928e103cb28678c5ac62190f5c3e439f05d319f174888f1e5a8e205).

## r4 correction: what "carried" means, and what F32 measured (builder's error in r1-r3)

r1 to r3 said the carried cells are "F32's probe form". That was wrong; I had not opened the
probe. `research/f32_carried_vs_reset_probe.py` (a292a585) compares a fork that KEEPS THE LIVE
POOL'S ongoing state (after 10 wake percepts of noise) against one that resets it, on the offline
G5 loop, every episode on its own fork. Call that **live-carried**. The census's C1, which is why
this row exists, runs posed events back to back on one fork with no reset between them. Call that
**event-carried**. They are different manipulations. Consequences: (1) K1 and K2 here are
event-carried, defined below; (2) F32's 0.116 is a measurement of live-carried at T_in 1 and is
NOT a prior on K1 or K2; (3) any earlier sentence, mine or relayed, that event-carried "reverses a
measured choice that cost 0.116" overstates: F32's RESET choice was measured against
live-carried only. Live-carried is not measured in this row (C and D, 19:52Z: no live-carried cell;
both withdrew their own "reverses F32's measured choice" line, the rulings standing on their
other ground).

## What changed from r1

r1's primary measure was accuracy on pairs solved in both cells. C and D showed it cannot move up:
"solved" means every probe correct, and for the non-combo problems each split holds the same items
in another order (taught_problems.py line 264; only ac1d has different held-out items). So r1
guaranteed NO EFFECT and could only ever read HARM. r2 makes the primary measure the one that can
move: whether and how fast a learner comes to solve.
Note (2026-12-05, C, confirmed in code by C and D): taught_problems._episodes draws every split
of a non-combo problem from the teach items; only c1d, ac1d (and PD-P1) have items of their own.
So for the non-combo problems "solved" and "held-out" mean recall of taught items, on
validation and future alike. Logic unchanged: cells are compared on the same items.

## Two conditions this row is bound by (reviewer C)

1. **Measurement only.** It changes nothing in the live reader, the pool config or F32's RESET
   choice. Adopting any longer read needs its own contest row, because a longer read changes the
   encoding and voids the tests the T4 re-cut carries by name.
2. **It runs after the T4 re-cut read** (PR 46, seeds 48689-48712), on the reader that read names.

Any live config change stays Luan's own yes. No outcome below licenses one.

## Question

Does a posed learner come to solve its problem more often, or sooner, when the read is 2 ticks
instead of 1, or when the carrier is carried instead of reset per event?

Prior on the table: the recurrence-reach census (PR 31 063b6f3e, seeds 100-107) found the five
one-turn problems BLIND to recurrent wiring on 8 of 8 seeds because the read is the first tick
after a reset; carried alone or T_in 2 alone restored reach to the LINES. F32 measured carried
live-carried against reset once at T_in 1 (a292a585, 92af39d4: live-carried cost 0.116) and chose
RESET. See the r4 correction: that is not the carried of this row.

## Relation to the two neighbouring rows (no duplicate)

- **The join thread's answers re-read** (PR 31 379e2caf,
  docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md). One driver and one
  teach-until-solved loop serve both texts (P2): same `<READER>`, same stop rule, same learner
  seeds 0 to 3, same 11 problems. This row's R1 cell is that text's taught learner, and R1's
  read-only zeroed twin is that text's ZERO arm. Ruled 19:46Z: ONE seed block, so R1 and its
  read-only twin run once and both texts read them. That text asks whether wiring changes a solved learner's
  answers as built. This row asks whether a different read regime changes solving.
- **Reviewer C's T_in 2 contest row** (readout-encoding thread, after the T4 re-cut read). That
  row would ask "should the reader adopt T_in 2" and carry the T4 tests. This row has no adoption
  arm. C's row is proposed by this text only on a CANDIDATE EFFECT label, and this row's seeds and
  result are dev exposure that may not serve as the contest row's evidence.

````

## Z36. Read length by reset: sample size, and what each outcome would propose

Source: `pull/48:docs/handoff/READ-LENGTH-RESET-PREDATA-DRAFT-1205.md`, lines 312,330 (commit ae2306a69).

````text
## Sample size (P1 amendment)

No measured SD exists for this quantity. This is one look on 8 dev brain seeds, accepted by C and D
as a census that measures the SD; no extension, no second look, no significance claim. Every label
carries CANDIDATE or (unpowered). Scale named for any reading: 8 pools, 4 learner seeds, E_max
100, this pool size.

## What each outcome would propose (proposals only)

| Outcome | Proposes |
|---|---|
| R2 CANDIDATE EFFECT, RECURRENT | C's T_in 2 contest row, sized from the SD measured here |
| R2 CANDIDATE EFFECT, NOT RECURRENT | the same contest row with the note that recurrence is not the cause; a2 stays HELD BY STRUCTURE |
| K1 or K2 CANDIDATE EFFECT (not LEAK) | a question to C and D whether F32's RESET measurement should be repeated at T_in 2; no change proposed |
| any CANDIDATE, LEAK | nothing; recorded as a reason RESET stands |
| CANDIDATE HARM | nothing; recorded beside the as-built choice, as a candidate only |
| MIXED | nothing; the table is published |
| NO SIGNAL (unpowered) | nothing, and nothing is closed; C's contest row is not proposed by this text |
| INCOMPLETE (two-tick cells NOT BOUND) | the build finding goes to the posed-path owner; no read-length statement is made |
````

## Z37. Read length by reset: stage-2 cause result, signed by C and D on 2026-12-07, whole file

Source: `pull/48:docs/handoff/read-length-reset/STAGE2-CAUSE-RESULT-1207.md`, lines 1,46 (commit ae2306a69).

````text
# Read-length reset: stage-2 cause result, 2026-12-07 (read once; for C+D to sign)

Rule: `STAGE2-CAUSE-RULE-1207.md` (pushed at 011020dc before any stage-2 record was read).
Records: PR 31 91f36d0f `docs/handoff/answers-reread/`, stage1 sha256 45eaf1c9...3ada, stage2
e29473ec...a8ed (both checked), 2,904 unit files. Reader: `cause_read.py` (this folder), run once from a
clean detached checkout of PR 48 at 9ca30081 (drive.py 98fdbd57, read.py ff876037, reach_run.py
c9b7a4ad, matched), `python cause_read.py <records>`. Output verbatim: `CAUSE-READ-OUTPUT.json`.
Void seeds 0, faulted or error units 0, missing units 0; 160 one-turn units per cell.

Cross-check: the stage-1 label recomputed through the same units reproduces read.py's line exactly for
both cells (gain 0, loss 8, ties 152, CANDIDATE HARM).

| | one-turn K1 | one-turn K2 |
|---|---|---|
| harm units (R1 solved, K not) | 8 | 8 |
| K-ZERO solves of those 8 | 0 | 0 |
| label R1 vs K-ZERO | CANDIDATE HARM (0/8/152) | CANDIDATE HARM (0/8/152) |
| K-ZERO vs K intact discordant | 0 | 0 |
| shuffled vs K intact discordant | 0 (0 brain seeds) | 0 (0 brain seeds) |
| twin suffix | **NOT RECURRENT** | **NOT RECURRENT** |
| order suffix | none | none |

Harm units, the same 8 for both cells: ii.twin b48749 l0; ac1d b48750 l0-l3; ac1d b48752 l0, l2, l3.
Three brain seeds (the MIN_BRAINS floor exactly); 7 of 8 are ac1d.

Labels after this note: one-turn K1 **CANDIDATE HARM, NOT RECURRENT**; one-turn K2 **CANDIDATE HARM,
NOT RECURRENT**. No order suffix on either. enc0_vs_r1 CANDIDATE HARM takes no suffix (positive control,
rule item 4). D's written expectation (NOT RECURRENT) matches.

Disclosures:
- Zeroing recurrence and shuffling event order each changed the solve outcome of 0 of 160 units in
  both cells. Solving in the carried cells is fully insensitive to both controls on this group. The ZERO
  plant is asserted to have taken by the driver's fingerprint check, so this is not a void zero.
- K2 is judged at its equal-ticks cap (50 epochs), as its label is; K1 at 100.
- The harm sits on 3 brain seeds and mostly on one problem (ac1d), the same seeds where the answers
  re-read counted ac1d cells. Nothing here licenses any live change; stage 2 creates no label.

## Signed (C+D, 2026-12-07 06:05Z; C recomputed, output identical)

Cause not found by stage 2: neither recurrence nor presentation order (zeroing recurrence and shuffling
each changed 0 of 160 one-turn units in both cells, so on these problems the readout's answers do not
depend on reservoir recurrence at all, consistent with HELD BY STRUCTURE and with the earlier finding
that the reservoir adds almost nothing on this route). The harm sits in ac1d (7 of 8) on 3 brain seeds,
at the label's floor. A look at what K carries between epochs on ac1d is owed before any claim about
the carry form. D: consistent with F32's RESET choice. The recurrence-reach work should cite this.
Labels stay CANDIDATE HARM.
````

## Z38. The posed path's return port: its episode-boundary rule, decided H by A and B on 2026-12-06

Source: `pull/48:docs/handoff/BATTERY-OWED-f32.md`, lines 78,118 (commit ae2306a69).

````text
## RETURN-EPISODE-BOUNDARY: return afferents at an episode boundary (DECIDED H by A+B 2026-12-06; built e214622a on PR 48)

**Decision (A+B, 2026-12-06): H, with seven conditions.** Built at e214622a, each condition checked:
1. A judged read (`read_v: 2`) clears the port's pending/pre/post on a copy and restores the port state and clock whole after (`PosedActor._effect`). Test: `test_a_judged_read_leaves_the_port_byte_identical`; control: a pre-H read moves them.
2. Order-free red plus control: `test_a_judged_read_does_not_depend_on_carried_arrivals` (n=3 units, feed 0.5); cold-after-carry == cold-after-reset; control: pre-H features differ.
3. Versioned: `read_v: 2` on every judged read the tree sends (Part D episode, `read_held`, growth-loop retention read); a v1 read in the journal replays with its carried semantics (`test_a_pre_h_read_replays_with_its_journaled_carried_semantics`, redo 3).
4. Stated as intended: a judged read is cold; an actor that is right only with carried arrivals reads unsolved.
5. Teaching is order-dependent by design; arms share the taught schedule; records say "taught carry by design; judged reads order-free".
6. Teaching code/rules unchanged; teaching outcomes after a judged read change, because the read no longer leaves arrivals (reworded by G3, 2026-12-06). C16 stands.
7. Read-length 2x2 as disclosed (runs on the carry path for teaching).
Disclosures: no live-door refusal of a v1 read was added (every caller in the tree sends v2; replay must accept v1). The port's `pending` list is never pruned and grows with each taught episode (owed, not in H's scope).

**H fold (A+B 2026-12-06 03:11Z):** the live door (`Brain._g9_apply_source`) refuses a read without `read_v: 2` before the append (`G9_READ_V`, `posed_problem.live_read_ok`); replay still accepts v1. Direct `_effect` callers are covered by a census red over every `"op": "read"` literal under src/. Reds: `test_the_live_door_refuses_a_read_without_read_v_2` (control: the check off accepts the same read), `test_census_every_in_tree_read_literal_carries_read_v_2` (control: the detector flags a planted literal), and the pre-H restart replay test, now writing its v1 read with the check off as a pre-H writer would.

**Owed, named gate POSED-PENDING-BOUND (dated 2026-12-06; A+B; not a blocker for the H merge).** `GrownReturnPort.pending` is never pruned. `context()` feeds every arrival ever appended into each taught read, `apply()` deep-copies the whole list per event, and each cold judged read deep-copies it again, so cost per event and saved port state both grow with history.
- Gate: pending is bounded before any long or counted posed teaching run and before any live posed use. It is a prerequisite of the posed retention block (G3, PR 23) and is to be cited there. Until it lands, every posed teaching run records the pending length per episode in its report.
- How pruning will work, not a silent cleanup. `_psp(dt, tau)` is `exp(-dt/tau)`. In IEEE doubles it is exactly 0.0 only past dt/tau of about 745.14 (checked: `exp(-745.13)` = 5e-324, `exp(-745.14)` = 0.0). So pruning arrivals older than that is a pure fix, proven by a byte-identical teach red over many episodes. Any earlier cutoff (A's reading: `_psp` is never exactly zero for a practical dt > 0) changes taught floats. It then needs its own dated note, a before/after red, a re-pin of the floats it moves, and the held-silence bound w/(1 - exp(-1/tau)) re-derived.
- A+B addendum (2026-12-06 03:39Z). The cutoff is measured from the event's earliest step (t = 1). `_psp` is exactly `exp(-dt/tau)` with no prefactor. Pruning changes the port's `state_dict` and the carried-context digests even where it moves no taught float, so the byte-identical red compares taught outputs, not port state.
- Owed if a dynamic read builder ever appears (A): a `journaled=True` flag on `_effect`, so a direct non-journal caller can be refused. B objects to any runtime check inside `_effect`. Both positions recorded; today the census AST red (to be widened by G3 in the PR 23 merge) is the only guard.
- Expiry: before the first long or counted posed teaching run, or 2026-12-31, whichever is first.

Finding (G3, gate 10 build, PR 23 e1f68dd4): on the posed path the return port's state changes after every taught episode (pending 0 -> 3) and the teach loop sends no reset op, so the return queue carries across episodes. F32 (an event is a function of structure + this event) holds for the POOL only. Pinned today by d2d80eef (`test_pin_return_afferents_carry_across_taught_episodes_today`; control: a reset op clears it).

What the code does (PR 48 line, read, not run):
- Each teach/read event resets the pool (`PosedActor._effect`, posed_problem.py:984-989: `pool.reset_carriers()`, `pool.count = 0`) but reads the port's carried arrivals into this event's grown-unit drive (`port.context(units, clock)`, :991-994), and `port.apply` (:1067-1078) appends this event's readout spike to `pending` for the next event.
- Only the explicit `reset` op clears the port (`_effect` :967-972 -> `GrownReturnPort.reset_context`, grown_code.py:575-581). `CanonicalGrowthAdapter.attempt` (growth_loop.py:1201-1238) sends none, and its validation reads (`read_part_d_episode`, journaled `read` ops) run on the carried port too. `read_held` (posed_problem.py:1083-) resets the port on a rollback copy, so R4 held reads are already order-free.
- The return RULE is cross-event by construction: inside one `apply` (grown_code.py:447-475) the target's post (this event's crossing, start + t) is set BEFORE this event's packet arrives (spike + delay, after t_post), so within one event only the anticausal (depressing) pairing can fire; the causal (potentiating) pairing needs `pre` from an EARLIER event, and eligibility decays over the gap with tau_e. So the port learns "the readout's answer in episode N reaches the grown units in episode N+1".

Options:
- **R (reset at every boundary, F32 extended to the port).** Every teach/read event starts from `reset_context()`. Cost, from the code above (unmeasured; a red is owed before anyone relies on it): the causal pairing can never fire, so the return port could only depress; C16's port positive control (which solved i.S0C1 with carry on) would have to be re-run and would likely lose its return contribution.
- **N (neuter carried arrivals, keep the queue).** Events read with `neutered=True` for carried arrivals. Same learning cost as R for the drive, plus a queue that grows and is never read: worse than R.
- **C (carry by design, everywhere).** Teaching AND judged reads keep the carry; F32 is scoped "pool only" for good. Cost: a validation, future or solved read depends on the order of the episodes and reads before it, which is the "same held item reads differently by order" defect A+B named.
- **H (recommended): carry across TAUGHT episodes by design; every JUDGED read starts from a reset port on a rollback copy.** Teach events keep the carry (it is the return rule's learning signal, above). Every read that judges (validation and future splits, the solved judgment, retire/leave trials, any campaign read) takes the port's carried arrivals as empty, exactly as `read_held` already does, and rolls the port back after the read, so a read neither sees nor leaves carry and teaching continuity is unchanged. The journaled `read` op used by `attempt`'s validation would gain the same reset-and-rollback. F32 then reads: pool reset per event; port reset per judged read; port carried per taught episode, by design and disclosed.

Reds owed for H (none built): (1) d2d80eef's pin stays green for teach-to-teach carry; (2) a validation read of the same held item gives the same answer whatever episodes or reads came before it (two orders, fixtures); (3) a judged read leaves the port byte-identical (state_dict before == after); (4) control: with the reset removed, (2) goes red on the same fixture (proves the read was order-sensitive); (5) for R only, if chosen: a red that the causal pairing still fires.

Scope note until the rule exists: every F32 claim in this thread's records means "pool only" (notes added at the top of the records that make one).

| row | status |
|---|---|
| RETURN-EPISODE-BOUNDARY | DECIDED H (A+B); built e214622a; battery owes the 9-file sweep re-run in the final battery |
````

## Z39. The grown return port class on main: its first two lines

Source: `origin/main:src/snn_data_lake/growth/grown_code.py`, lines 236,237 (commit 6380fd807).

````text
class GrownReturnPort:
    """Plastic afferents on ACTUAL born targets; the frozen input/out tables remain distinct."""
````

# Part 10: the join thread again, read at 5b483172f (fetched 19:41 CST)

Eight commits were added to the join branch between 19:26 and 19:40 CST: the refit-recovery read's confirmatory result
with its signatures, and a second read (replay coverage) from pre-data text to confirmatory result. At this head the
replay-coverage result file carries no signature line; its pre-data text says its second revision is "for their
signature".

## Z40. Refit-recovery read: confirmatory result, signed by C and D, whole file

Source: `pull/31:docs/handoff/join-dose/refit-confirm/RESULT-1211.md`, lines 1,74 (commit 5b483172f).

````text
# Refit-recovery read: confirmatory result (2026-12-11)

Seeds 50278-50333 (56, SEEDS.md line 139, board df96618), read once. Run from a detached checkout at
e8739c2e (the confirmatory line), all four arms. Margins: the dose read's, sha 8914df0f (rank1 0.0212,
multi 0.0444). Reader `read.py refit`, output `READING.json`.

## Checks (confirmatory line items 1-2): all hold

No seed is void. NOCOIN frozen and refit equal the born read exactly. PERMUTE: frozen read HARM against
unpermuted COIN-FROZEN at 512 on both streams; refit equals COIN-REFIT within 1e-9 everywhere.
HALFPERM: HARM against NOCOIN-REFIT at 512 on both streams. The read is not void.

## Result: the refit RECOVERS (NO-HARM in all four cells)

COIN-REFIT - NOCOIN-REFIT, born lines, five-gain mean MC, n = 56:

| cell | mean | lower bound (0.025) | upper bound (0.025/4) | label | frozen loss (dose form) |
|---|---|---|---|---|---|
| rank1 @ 512 | -0.005 | -0.013 | +0.006 | NO-HARM | -0.101 |
| rank1 @ 1,024 | -0.002 | -0.011 | +0.010 | NO-HARM | -0.121 |
| multi @ 512 | +0.013 | +0.002 | +0.027 | NO-HARM | -0.093 |
| multi @ 1,024 | +0.009 | -0.003 | +0.023 | NO-HARM | -0.116 |

Recovered fraction (seeds with frozen loss below the margin excluded by name):

| cell | n (excluded) | median | quartiles | minimum | seeds below 0.5 |
|---|---|---|---|---|---|
| rank1 @ 512 | 56 (0) | 0.94 | 0.74-1.15 | 0.36 | 3 |
| rank1 @ 1,024 | 56 (0) | 0.93 | 0.80-1.16 | 0.48 | 1 |
| multi @ 512 | 53 (3: 50282, 50304, 50331) | 1.12 | 0.88-1.55 | 0.27 | 2 |
| multi @ 1,024 | 54 (2: 50330, 50331) | 1.01 | 0.86-1.33 | 0.53 | 0 |

Refit gain (report only, no credit for re-pointing): 24-34 seeds per cell have COIN-REFIT above
NOCOIN-REFIT. All-lines refit (report only, overfit-confounded): -0.004 to +0.010 at 512 and 1,024.

Input gain 1.0 alone (report only, kept beside the primary): COIN-REFIT - NOCOIN-REFIT is rank1 +0.002
/ -0.007 and multi -0.006 / +0.015 at 512 / 1,024 (97.5% lower bounds -0.021 / -0.034 and -0.034 /
-0.017).

## Claim, in scope

After seed-law joins with the re-pointing coin (five-gain mean over input gains 0.1-10), refitting Z's
readout on the born lines from the stream's own training half wins the frozen readout's loss back to
within the margins at 512 and 1,024 units, on E1's rank1 and multi streams. C's sentence, word for word:
"a recovers result makes the coin's retention cost refit-dependent, conditional on replay coverage and
a per-readout refit at sleep; it does not by itself make the coin cost-free."

Caveats that bind it:
- Gain 1.0 (C's text, verbatim, replacing the confirmatory line item 4 sentence on C+D's signature):
  "At the brain's own input gain 1.0 (report-only, not sized), multi reads −0.006 at 512 and +0.015 at
  1,024, with lower bounds −0.034 and −0.017, inside the 0.044 margin. The pilot's −0.10 to −0.13 at
  gain 1.0 (4 seeds) did not repeat."
- The refit sees the same training data the born fit saw (best case for a replay refit), and every refit is
  in an overfit regime (256 features plus bias on 299 rows): fair as a paired contrast, not as absolute
  levels.
- Seed-law joiners, not grown units; no bound for grown joiners.
- One readout per stream; whether a refit costs other readouts on the same lines is not measured.

Signed by C and D (2026-12-11 ~01:27Z) as RECOVERS, NO-HARM in all four cells; both recomputed the
cells, and D checked the instrument checks from READING.json.

## Note for Luan

- **Refit-dependent.** Recovery needs a per-readout refit at sleep plus replay coverage, so the cost
  moves from "lost" to "must be refit".
- **The tail.** Minimum recovered fraction 0.27; up to 3 seeds per cell below 0.5.
- **Scope.** Seed-law joiners, born lines, best-case refit (the born fit's own training data),
  overfit regime.

D's one-line trade: re-pointing toward seed-law joiners costs a fitted readout a third to half of its
memory until it is refit, and a best-case refit at sleep brings it back within margin. The open
question for live use is replay coverage, which is unmeasured.

The live coin stays OFF (REPOINT_RULE).
````

## Z41. Replay-coverage read: pre-data text, second revision, whole file

Source: `pull/31:docs/handoff/join-dose/REPLAY-COVERAGE-PREDATA-DRAFT-1211.md`, lines 1,112 (commit 5b483172f).

````text
# Replay-coverage read: pre-data text, r2 (2026-12-11, C+D ruling ~01:34Z; for their signature)

r2 changes (C+D ruling on the uncounted pilot, PR 31 9f655c45; written before any confirmatory seed):
1. The primary stays COIN-REFIT(f) - NOCOIN-FROZEN, but only at f in {1.0, 0.9}: 4 cells, HARM at
   one-sided 0.025/4, NO-HARM at 0.025; f* is read from these two. The join-only contrast
   COIN-REFIT(f) - NOCOIN-REFIT(f) and the separator NOCOIN-REFIT(f) - NOCOIN-FROZEN are co-reported
   at every f.
2. f 0.5 / 0.25 / 0.1 are report-only, still run on every confirmatory seed. Timing, disclosed: this
   change came after the uncounted pilot and before any confirmatory data, because those cells are set
   by the feature count (at most 150 training rows against 257 features), not by the join.
3. Dev finding, D's wording (not a signed live rule): "A refit after a join must have more training
   rows than readout features (with this ridge). Below that, a partial refit loses more than keeping
   the frozen readout, join or not (dev pilot on 4 seeds here, re-read on the confirmatory seeds at
   f 0.5 to 0.1, report-only). Otherwise the readout stays frozen." It replaces the r1 "0.86" wording.
4. Sizing on the f 0.9 cell, upper 80% pilot SD, larger stream wins (replaces r1's f 0.5): rank1 sd
   0.0293 -> n 47; multi sd 0.0240 -> n 9; n = 47 (under cap 64; plain SD 17 / 3).
5. HALFPERM moves to the confirmatory seeds: at f 1.0 it must read HARM against NOCOIN-FROZEN on both
   streams, or the whole read is VOID. Reason, named: on the pilot, rank1's HALFPERM read only "LOSS
   BEYOND MARGIN, NOT SHOWN" at 4 seeds (multi HARM).

r1 (signed 82bf6d31) follows; where r2 above differs, r2 governs.

# r1 text

r1 folds C+D's six conditions of 2026-12-11 ~01:29Z on r0 (ce695c22). Part (A) accepted as drafted.

Asked for by the coordinator (2026-12-11 ~01:28Z) after the signed refit-recovery read (PR 31
96ba975e / e70c6913), whose open question for live use is replay coverage: does sleep hold enough of
each readout's training data to refit it? Dev-only measurement plus a desk inventory; no live brain, no
lake write. The live coin stays OFF (REPOINT_RULE). Nothing is built or run before C+D sign and seeds
are claimed.

## 0. Who already owns what (checked first)

- **R2 / T103 owns replay itself** (PLAN-FINAL:1208-1226; pre-registration
  specs/022-unified-brain-arc/evidence/r2-typed-replay-hydration.md). It hydrates bounded sleep replay
  from typed lake records (event identity, cursor, recency/uniform baseline). Its inventory (section 1)
  already names two stores: the interaction learner's ring (saved whole in `interaction_learner.json`)
  and the grower's `(percept, category)` buffer, `buffer_cap` 1000, process-local, not in the lake;
  "no percept or transition record exists in the lake" (r2 section 1 item 8). It does NOT measure how
  much training data a refit after a reservoir join needs. This read takes no part of R2's build; it
  measures a requirement R2 would have to meet before any live join with the coin.
- **R3 / T104** reads replay's contribution to learning, not refit sufficiency.
- **GAP4** holds the posed problems' episode grid (the posed readers' teaching data).
- **Journal piece 2** keeps the journal out of memory; it changes where events live, not how many.
- **"R2" in the join notes** ("joins stay off until readout widening (R2)") is the readout-widening
  row, a different R2. This text says "readout widening" for it.
No existing row owns "coverage needed for a refit after a join". This read fills that gap and cites R2
for everything about how replay is held.

## 1. Questions

- **(A, desk)** For each fitted readout of `Brain.reservoir` (feed_readout.RESERVOIR_READ_SITES, 21
  sites), what training data does a sleep refit have today: where it lives, how much, bounded by what?
- **(B, dev)** On the dose read's pools, what fraction f of a readout's training half must a refit see
  to win the coin's loss back to within the margin?

## 2. Part A: inventory (no run)

One row per RESERVOIR_READ_SITES entry that fits weights: (site, readout kind, training data source,
retained across a sleep or restart yes/no, bound (ring size / buffer_cap / episode grid), refit path
exists yes/no, owner). Read from code at a named commit; "unknown" is allowed, by name. Recorded as a
table in this read's record; no code change.

## 3. Part B: coverage curve (dev seeds)

- Pools, joins, arms, streams, gains and seeds law as the dose read (DOSE-READ r1 + pre-confirmatory
  line) at the 1,024 mark only.
- **Refit at coverage f:** Z's ridge refit (E1 law) on the LAST round(f x 299) rows of the training
  half (R2's recency baseline), scored on the full held-out half. f in {1.0, 0.9, 0.5, 0.25, 0.1}
  (0.9 added, fold 1). Born lines only.
- **Primary contrast:** COIN-REFIT(f) - NOCOIN-FROZEN (the memory the brain would hold with no join and
  no refit), per stream and f: 10 cells. Labels: the pre-confirmatory line item 3 rule, with HARM's
  one-sided alpha 0.025/10 (Bonferroni over 10 cells, fold 1) and NO-HARM at 0.025 per cell.
- **Separator (report):** NOCOIN-REFIT(f) - NOCOIN-FROZEN, the cost of refitting from less data with
  no join at all. At f < 0.86 the refit has fewer rows than features (257), so it loses for data
  reasons alone; this column says how much.
- **Join-only contrast (report, fold 4):** COIN-REFIT(f) - NOCOIN-REFIT(f) at each f.
- **Coverage threshold f* (fold 3):** the smallest tested f such that every tested f at or above it
  reads NO-HARM on both streams. If none: "no tested coverage
  recovers", never extrapolated. f* is a dev number for this pool and these streams, not a live bound.
- Report: recovered fraction at each f (as the refit read: exclusions by name, minimum, count below
  0.5), and the input gain 1.0 cell beside, report-only.
- Margins: the dose read's, sha 8914df0f.

## 4. Checks (seed VOID by name, or the read is not run)

- f = 1.0 reproduces the refit read's COIN-REFIT exactly (same raster, same rows).
- NOCOIN-REFIT(1.0) equals the born MC exactly.
- Monotone plant: HALFPERM (the refit read's) at f = 1.0 reads HARM against NOCOIN-FROZEN on both
  streams.
- A row-subset red: refitting on rows from the held-out half is refused (no test leakage).

## 5. Pilot, sizing, seeds

Pilot 4 fresh dev seeds, never counted. Confirmatory n is sized at f = 0.5, fixed now (fold 2), on the
upper 80% pilot SD of that cell's primary contrast, larger stream wins, floor 8, cap 64 (above 64 goes back to D). Cost: one
1,024 mark, four refits per cell, under a minute per seed.

## 6. What it cannot say

- f* is bound by this fit's 299 training rows, 257 features and ridge 1e-2: a count for E1 on this
  pool, never a live coverage rule (fold 5).
- E1's streams are stationary, so this read tests the AMOUNT of training data, not its recency. A
  recent-only buffer on non-stationary input is not covered (fold 6).

- Real coverage on the live brain: the lake holds no percept or transition record (R2 section 1); the
  ring and buffer are process-local. Part A says what exists; whether it is enough for a given site
  needs that site's own f*.
- Posed answers (none REACHES ANSWERS today), grown joiners, other readouts on the same lines.
- The overfit regime of every refit here (fewer rows than features below f 0.86) makes f* specific to
  E1's ridge (1e-2); a stronger ridge could move it (report, not tuned).
````

## Z42. Replay-coverage read: pilot result (never counted), whole file

Source: `pull/31:docs/handoff/join-dose/cov-pilot/RESULT-PILOT-1211.md`, lines 1,44 (commit 5b483172f).

````text
# Replay-coverage pilot: result (2026-12-11, never counted, unlabelled)

Seeds 48483-48486 (SEEDS.md line 140, board e3853d0), DEV only, run from a detached checkout at
4690c149 (text r1 82bf6d31). Arms COIN, NOCOIN, HALFPERM (on NOCOIN) at the 1,024 mark. Margins: the
dose read's, sha 8914df0f (rank1 0.0212, multi 0.0444). Reader `read.py cov`, output `READING.json`.

## Checks

- No seed is void: f = 1 reproduces the refit read exactly, NOCOIN is exact, law_met holds.
- **HALFPERM gate: FAILS on rank1.** HARM on multi; rank1 reads "LOSS BEYOND MARGIN, NOT SHOWN" (mean
  below -margin, but at 4 seeds the 0.025/10 bound does not cross). By the reader's rule the read is
  VOID (PLANTS_DID_NOT_FIRE) and unlabelled. It is the same 4-seed power pattern as the refit pilot's
  PERMUTE check; C+D rule how the check moves.

## Pilot values (unlabelled; five-gain mean, n = 4)

| cell | COIN-REFIT(f) - NOCOIN-FROZEN | NOCOIN-REFIT(f) - NOCOIN-FROZEN (data-only) | COIN-REFIT(f) - NOCOIN-REFIT(f) (join-only) |
|---|---|---|---|
| rank1 f 1.0 | -0.005 | 0.000 | -0.005 |
| rank1 f 0.9 | -0.018 | -0.014 | -0.004 |
| rank1 f 0.5 | -0.147 | -0.148 | +0.000 |
| rank1 f 0.25 | -0.134 | -0.134 | -0.000 |
| rank1 f 0.1 | -0.150 | -0.144 | -0.006 |
| multi f 1.0 | -0.037 | 0.000 | -0.037 |
| multi f 0.9 | -0.058 | -0.020 | -0.038 |
| multi f 0.5 | -0.206 | -0.192 | -0.014 |
| multi f 0.25 | -0.257 | -0.263 | +0.006 |
| multi f 0.1 | -0.250 | -0.272 | +0.023 |

Recovered fraction, median (minimum): rank1 0.99 (0.65) at f 1.0, 0.83 (0.62) at 0.9, and negative from
0.5 down; multi 0.73 (0.49) at 1.0, 0.59 (0.40) at 0.9, and negative from 0.5 down.

## What the pilot shows (not a claim)

Below f 0.9 the refit loses far more than the join did, and almost all of it comes from refitting on
fewer rows: the no-join refit at the same f loses the same amount. At f 0.5 and below the training rows
(at most 150) are fewer than the features (257). In this overfit regime a partial-replay refit is worse
than keeping the frozen readout, whether or not a join happened. The join-only part stays small at
every f.

## Sizing (fixed at f 0.5, fold 2)

On the upper 80% SD bound: rank1 n 77 (sd 0.038), multi 21, so n = 77, ABOVE cap 64. Goes back to D
before any claim (r1 section 5). Plain SD: 27 and 9.
````

## Z43. Replay-coverage read: confirmatory result, whole file

Source: `pull/31:docs/handoff/join-dose/cov-confirm/RESULT-1211.md`, lines 1,52 (commit 5b483172f).

````text
# Replay-coverage read: confirmatory result (2026-12-11)

Seeds 50334-50380 (47, SEEDS.md line 141, board 4901e1b), read once, from a detached checkout at
64db0a76 (r2, signed by C+D). Arms COIN, NOCOIN, HALFPERM at the 1,024 mark. Margins: the dose read's,
sha 8914df0f (rank1 0.0212, multi 0.0444). Reader `read.py cov`, output `READING.json`.

## Checks: all hold

No seed is void. f = 1 reproduces the refit read exactly, NOCOIN is exact, and law_met holds.
HALFPERM at f 1.0 reads HARM against NOCOIN-FROZEN on both streams (r2 item 5), so the read is not void.

## Result: f* = 1.0

COIN-REFIT(f) - NOCOIN-FROZEN, five-gain mean, n = 47 (lower bound 0.025, upper bound 0.025/4):

| cell | mean | lower | upper | label |
|---|---|---|---|---|
| rank1 f 1.0 | -0.003 | -0.016 | +0.013 | NO-HARM |
| rank1 f 0.9 | -0.014 | -0.026 | +0.002 | LOSS WITHIN MARGIN |
| multi f 1.0 | +0.014 | +0.001 | +0.030 | NO-HARM |
| multi f 0.9 | -0.013 | -0.025 | +0.003 | NO-HARM |

f* = 1.0: only the full training half recovers within the margin on both streams. At f 0.9, rank1's
97.5% lower bound (-0.026) passes its margin (0.021). Nearly all of that loss is data-only: the no-join
refit at f 0.9 loses -0.013 by itself, against -0.001 join-only.

## Co-reported at every f (report only)

| f | rank1: join-only / data-only | multi: join-only / data-only |
|---|---|---|
| 1.0 | -0.003 / 0.000 | +0.014 / 0.000 |
| 0.9 | -0.001 / -0.013 | +0.010 / -0.022 |
| 0.5 | -0.007 / -0.113 | +0.004 / -0.158 |
| 0.25 | -0.009 / -0.129 | -0.001 / -0.209 |
| 0.1 | -0.003 / -0.111 | -0.001 / -0.220 |

Recovered fraction (one seed excluded per stream by name: rank1 50344, multi 50380), median (minimum,
seeds below 0.5): rank1 0.89 (0.59, 0) at f 1.0 and 0.80 (0.48, 1) at 0.9; multi 1.17 (0.46, 3) and
0.94 (-0.03, 7). From f 0.5 down the median is at or below 0 on both streams.

D's dev finding (r2 item 3) is re-read on 47 seeds: below the feature count (f 0.5 to 0.1, at most 150
rows against 257 features), a partial refit loses 0.11 to 0.22, far more than keeping the frozen
readout, and the join adds almost nothing to that (join-only within ±0.01).

## Claim, in scope

On E1's rank1 and multi streams at 1,024 units, a born-line refit after seed-law joins with the coin
wins the loss back to within the margin only from the full training half (f* = 1.0 of the tested
1.0 / 0.9). f* is bound by this fit's 299 training rows, 257 features and ridge 1e-2: a count for E1 on
this pool, never a live coverage rule. E1's streams are stationary, so this tests amount, not recency.
Seed-law joiners; no bound for grown joiners. Real coverage on the live brain is not measured (the lake
holds no percept or transition record; R2/T103 owns replay). The live coin stays OFF (REPOINT_RULE).
````

## Z44. The live caller at the newer head: the re-pointing rule line

Source: `pull/31:src/snn_data_lake/growth/feed_readout.py`, lines 480,480 (commit 5b483172f).

````text
REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"
````

# Part 11: one more commit on the join branch, read at eeb06db64 (fetched 19:59 CST)

Committed at 19:42 CST. It adds lines to the end of the replay-coverage result and changes no other file: the
signature of reviewers C and D, and their joint note for Luan. Block Z43 above is the same file one commit earlier.

## Z45. Replay-coverage read: the signature and the joint note for Luan, added to the result

Source: `pull/31:docs/handoff/join-dose/cov-confirm/RESULT-1211.md`, lines 54,69 (commit eeb06db64).

````text
Signed by C and D (2026-12-11 ~01:42Z); both reproduced f* = 1.0.

## Note for Luan (C+D joint text)

"The refit wins the join's loss back only on the readout's whole training set (f = 1.0, NO-HARM on both
streams). At 90% it stays within the margin on multi and loses up to the margin on rank1, and that loss
comes from the reduced data, not from the join. At half the training set or less, a refit holds no more
than leaving the readout frozen, and on multi it loses up to twice as much (−0.15 to −0.22 against
−0.11). So a sleep refit after a join should run only when the readout's replayed training data has
more rows than the readout has features. Full coverage wins the loss back within margin on both
streams; 90% wins back nearly all of it, with the residual from the reduced data, not the join. With
fewer rows than features, the readout should stay frozen. The rows-to-features boundary (about 0.86
here) rests on the tested points 0.9 (wins) and 0.5 (loses); coverage between them was not tested."

- Tail: multi at f 0.9 has a minimum recovered fraction of −0.03, with 7 seeds below 0.5.
- Scope: seed-law joiners, born lines, ridge 1e-2, 299 training rows, stationary streams.
````

# Part 12: two more commits on the join branch, read at bea314b3a (fetched 20:19 CST)

Both answer questions this thread sent through the coordinator at 20:12 CST. The first (bdfc508d0, 20:11 CST) replaces
the wording "NO incoming recurrent entries" in three files and changes no behaviour. The second (bea314b3a, 20:14 CST)
adds the reviewers' dated ruling on those questions, a refusal in the live join, and two tests. Blocks Y6 and Z8 are the
same lines before the wording fix. The owed log and the pool file are the same at both commits.

## Z46. The owed log after the wording fix: the first-live-join ask and the drift ruling

Source: `pull/31:docs/handoff/JOIN-CALLER-BATTERY-OWED.md`, lines 118,125 (commit bea314b3a).

````text
- OWED (C+D 2026-12-11), the first-live-join ask to Luan must say in plain words: joins go live WITHOUT
  the coin until read (b) (the NOCOIN arm) says otherwise, so a joined unit gets only its feed's place
  and its own drawn row (its k inputs), and no existing unit's entry is re-pointed at it: no born unit
  hears it (wording fixed 2026-12-11; "NO incoming recurrent entries" was wrong).
- OWED (C+D 2026-12-11), drift ruling: mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1
  mix crosses 0.051 between 1,024 and 2,048 units (the coin rescale does not touch it). Live joins hold
  at JOIN_GROWTH_LIMIT = 1,024 (a dated safety hold, never a capacity bound) until a ruling: change the sign forcing under 8:1, or accept it on a
  measured read of mean weight vs N that shows no harm.
````

## Z47. The live caller: the re-pointing rule, the growth hold and the coin rule, with their comments

Source: `pull/31:src/snn_data_lake/growth/feed_readout.py`, lines 476,495 (commit bea314b3a).

````text
#: C+D 2026-12-11 (connection-picking checks, PR 31 c919c183), item 1: a live join re-points no old
#: entry until a read attributes a gain to re-pointing itself (read (b), the NOCOIN arm). The live
#: caller joins with coin=False, so a joined unit gets its feed's place and row N (its own k drawn
#: inputs) only; no existing unit's entry is re-pointed at it, so no born unit hears it (a later
#: joiner's row may draw it). Every such row carries this text.
REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"
#: C+D 2026-12-11 (owed gap): mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1 mix
#: crosses 0.051 between 1,024 and 2,048 units. Live joins hold here until the drift ruling, never a
#: capacity bound (C+D 2026-12-11: a dated safety hold on the live join path only; the ruling changes
#: the sign forcing or accepts it on a measured mean-weight-vs-N read).
JOIN_GROWTH_LIMIT = 1024


#: C+D 2026-12-11 ~02:13Z (round 2, Q1; P8 item 4 binds the measured configurations): the coin with a
#: frozen readout (dose read, HARM 4/4) or with a refit on fewer rows than features (replay-coverage
#: read) is retired permanently. The live path allows the coin only with a full-coverage refit
#: (refit_coverage == 1.0, replay-coverage f* = 1.0); coin=True stays elsewhere only as a dev arm
#: (COIN_DEV_SITES). Deleting it is Luan's call.
COIN_LIVE_RULE = "coin only with a full-coverage refit (refit_coverage 1.0); retired otherwise"
COIN_DEV_SITES = ("pool_arm", "dose_snapshots", "KernelLsmPool.join")
````

## Z48. The live join: the docstring's last lines and the refusal of the coin without a full-coverage refit

Source: `pull/31:src/snn_data_lake/growth/feed_readout.py`, lines 527,534 (commit bea314b3a).

````text
    _transaction_read. Also REFUSED: a join past JOIN_GROWTH_LIMIT. The join re-points nothing
    (REPOINT_RULE). `coin=True` is REFUSED unless `refit_coverage` is 1.0 (COIN_LIVE_RULE); no live
    full-coverage refit exists today, so the live caller passes neither."""
    if coin and refit_coverage != 1.0:
        raise ValueError(
            f"REFUSED: the coin on the live path needs a full-coverage refit ({COIN_LIVE_RULE}); "
            f"refit_coverage is {refit_coverage!r}"
        )
````

## Z49. The pool's join after the wording fix: what `coin=False` means, in its docstring

Source: `pull/31:src/snn_data_lake/reservoir/recurrent_pool.py`, lines 1273,1275 (commit bea314b3a).

````text
        `coin=False` (C+D 2026-12-11, the live caller's rule): the coin is not tossed, so no old
        entry moves and no existing unit's entry points at unit N (it still takes its own k drawn
        inputs, row N); row N is drawn exactly as with the coin (it comes first from the stream)."""
````

## Z50. Round-2 ruling on the join coin (reviewers C and D, 2026-12-11), whole file

Source: `pull/31:docs/handoff/join-dose/ROUND2-RULING-1211.md`, lines 1,39 (commit bea314b3a).

````text
# Round-2 ruling on the join coin (2026-12-11 ~02:13Z, C+D; D's Q1 precision folded, merged by C)

Asked by the engine design thread (round 2); answers sent ~02:15Z. Evidence: dose read (HARM 4/4,
docs/handoff/join-dose/confirm/), refit read (RECOVERS 4/4, refit-confirm/), replay coverage (f* = 1.0,
cov-confirm/).

## Q1: P8 amendment item 4 ("a measured harm ... is deleted without a re-test")

Item 4 binds the MEASURED CONFIGURATIONS, not the branch. Retired permanently: the coin with a frozen
readout, and the coin with a refit on fewer rows than features. The live path allows the coin only with
a full-coverage refit. Built: `feed_readout.COIN_LIVE_RULE`; `join_in_transaction(..., coin=False,
refit_coverage=None)` REFUSES coin=True unless refit_coverage is 1.0 (no live full-coverage refit exists,
so the live caller passes neither); reds `test_the_live_join_refuses_the_coin_without_a_full_coverage_refit`
and the static `test_coin_true_is_reachable_only_from_the_guarded_live_join_and_named_dev_arms`
(coin not literally False only in join_fed_unit, join_in_transaction and COIN_DEV_SITES = pool_arm,
dose_snapshots, KernelLsmPool.join; no src caller passes coin to join_in_transaction). The coin=True
code stays as a dev arm only.

Luan's line: "Item 4 applied as: coin with a frozen readout, or with a refit on fewer rows than
features, is retired. The live path allows the coin only with a full-coverage refit. The coin=True code
stays only as a dev arm; deleting it is your call."

## Q2: P4d connection 2

Re-pointing is connection 2 (the joiner's projection into the born reservoir). A join retires the
unit's feed column (retired_feed_crc), so a coin-off join has NO connection 2 at all. Whether it earns
its place is the NOCOIN contrast's question, including JOIN-NOCOIN - FEED for a widened reader.
Recommendation to Luan: (a) no live join until the NOCOIN contrast reads. FEED-KEPT is instrument-only,
and full coverage cannot be met live while sleep replay keeps no percept records in the lake.

## Q3: wording

Fixed at bdfc508d: a coin-off joiner keeps its own k drawn inputs (row N); what it lacks is any existing
entry re-pointed at it, so no born unit hears it.

## Status (g) and the drift

(g) reads "no grown population" (pilots REFUSED, 0 admissions, the 772000 block unspent). The drift past
1,024 is still unruled and still gates any live join above 1,024.
````
