# F5 v1 reach read: does a grown unit's v1 feed column reach another problem's reader? (pre-registration draft r2, 2026-12-15)

Owner: G3 (PR 102). The coordinator ordered it at 22:31Z, ahead of exam B4, after the v2 gain design was HELD
(f5-feed-gain-v2-DESIGN-1215.md sec 7). PRE-DATA: nothing has run. r1 folds lens A (CONFIRM WITH CHANGES, 8 findings)
and lens B (MATCHES WITH GAPS, 9 findings, probes at the already-used seeds 9001/9002 only) on p0 310e7ddaa (sec 7).
Constraint in force (Luan, 21:58Z): "Do not train the brain for the benchmark but rather refine a solution using the
engine to help it solve problems dynamically". This read chooses no parameter and scores no task.

**For the owner:** We built feed columns so that what one problem grows can reach another problem's reader. One test
pair showed no reach; a probe saw reach on two other pairs. This read checks all six pairs on fresh brains, once,
with a "columns switched off" arm beside every number. It is not a claim that carry helps solve anything.

**Label carried on every row and on the record (REACH-V1):** on fixed planted births, columns swapped at read time,
no labels. Feature or drive movement vs the zero arm. Not carry benefit or harm, not retention (P is not re-read),
not end-to-end (nothing is re-grown with zero columns).

## 1. What is measured

- **Fixtures.** Only the three problems the posed path accepts: ii.xor, ii.twin, c1d
  (growth_loop.CANONICAL_PROBLEMS); all six ordered pairs P -> R.
  - SEEN at BRAIN_SEED (F5-NULL-CARRY): ii.xor -> ii.twin.
  - PROBE-SEEN at 9001/9002 (F5 record sec 7.1): c1d -> ii.twin, ii.twin -> c1d.
  - NEVER-SEEN, the only cells that decide: ii.xor -> c1d, c1d -> ii.xor, ii.twin -> ii.xor.
  - Overlap disclosed: ii.twin is in g10_stage0 KEEP, c1d is G10-alpha's Q.
- **Per seed s and cell P -> R** (one fresh scratch home each, pytest-free, SNDL_LIVE_HOME_GUARD=1):
  1. `home.throwaway_home()`; `engine.brain.make_brain(seed=s, persist=True, multi_problem_port=True)`; factory
     seed = brain seed. Red: `brain._g9_on_live_home()` is False and NORD_HOME passes `home.assert_not_live_home`.
  2. PLANT, applied by the driver itself, scoped and restored: `taught_problems.solved -> True`, `BETA = 4`. Births
     are those P grows before a planted solve stops it (lens B: one batch, 9 units, on every probe). The claim does
     not extend to a genuinely solved P. BETA = 4 is planted for parity with the carry reds and, as far as can be
     seen, is not used on this path (P is a first problem, R is never run). A row without plant fields is refused.
  3. P posed UNSCOPED via `Grower.pose_taught(..., feed_law=...)` with the law block from
     `snn_data_lake.growth.feed_readout.apply_feed_law(brain.reservoir, s, P, unit_batch(unit_arm, k), projections)`
     (arguments as `tests/test_posed_trial_grower._args`); `brain.grower.run(P)` to its end state; births =
     `brain.grower.ledger.units()` of P. `brain._g9_refuse_live_feed_columns()` must return silently (scratch home).
  4. R posed bound with no law block (zero own table), as in the pinned red, and NOT run. R's `actor.feed` holds
     P's columns through the shared population.
  5. A P with zero births makes R's bind refuse (`PosedActor._join`, "a unit-less join needs a population with
     units"): counted ZERO_BIRTHS, no reach.
- **Arms on the SAME births (claim: "v1 columns on fixed births").** V1 = R's actor as bound. ZERO = R's
  `actor.feed` with the columns of P's unit ids scaled by 0, restored in a finally block (the swap of the pinned red
  `test_f5_null_carry_is_sub_threshold_drive_not_silence`). Read order per cell: ZERO, V1, ZERO, V1.
- **Reads**, on R's first teach epoch `tp.PROBLEMS[R].teach_epochs(s, 1)` (equal to the first epoch of the bound
  schedule), cold, label-free, per episode:
  - (a) FEATURES: `_features(actor, epoch)` exactly as in the pinned red (private `PosedActor._turn_features` on a
    deepcopy of `actor.reader.drive._pool`, afferents `{}`), whether V1 differs from ZERO and the count of differing
    lines; `posed_keys(eps)["keys"]` recorded beside it as the src cross-check.
  - (b) DRIVES: `PosedActor.held_output(epoch)` per-label drive hex, V1 vs ZERO (exact). Descriptive only.
  - (c) ANSWER: `held_output(...)[k][0]` (= read_held = `SpikingInteractionLearner.respond`, argmax, lowest index
    on ties). Descriptive only: on an untaught R it ranges over the brain's chat labels, not R's task labels, and a
    rank code can move without moving it.
  - Per seed: phi = `grown_code.segment_psp` of P's units on R's texts (max, number > 0); P's birth count; drive at
    phi = 1 = `pool.g * sum|col| / pool.THR` over P's columns (a CEILING: it can exceed 1 while realised phi of about
    0.4-0.7 stays below threshold). Descriptive only.
- The runner computes no label match, accuracy or score on R (red).

## 2. Seeds

Seeds 9380-9387 (8 fresh brain seeds in G3's SEED_BLOCK), CLAIMED on the board: SEEDS.md line 176, appended
2026-12-15T23:00:19Z (SEEDS.md sha256 cb47ace5d4361d1ee64338de9566482a0bcb5d52dd9d85d890b04b9ff3aa3c49 after the append,
176 lines), with the note that 9001/9002 are exposed by lens B probes and never counted. Refused before the claim:
9700-9707 (SHOWCASE-EXP numpy seeds 9700+s, lines 91/153), 9640-9647 (RIW r1 block 9599-9699, line 79). Repo check of
9380-9387 (main, PR 23, 89, 17, 14, design-rows-docs-1205): no hit; nearest base SHOWCASE aug 9300+s, s <= 11.
Any substitute excludes BRAIN_SEED, 9001, 9002 (exposed by lens B probes, never counted) and every seed spent or
claimed on the board. Pinned with the runner sha in the record before the first run. Excluded from any later r2
confirmation. Each seed runs all six cells: 48 runs. A crash re-runs the SAME seed and cell, never a new seed.

## 3. Report (zero arm beside every figure)

The zero arm is the reference; arm repeatability is the instrument check: both ZERO reads byte-equal, both V1 reads
byte-equal, and R's feed equal to the bound columns after the reads. A mismatch at any seed faults the whole cell (INSTRUMENT FAULT); "more than one faulted cell" counts over all six cells.
Per cell, with the episode count per epoch beside each (4 for ii.xor, 4 for ii.twin, 32 for c1d, measured at seed 9001; power differs by cell):
- REACH = seeds where (a) differs on at least one episode; (b) and (c) seed counts beside it;
- the median and maximum differing-line count;
- phi: seeds with any P unit firing on R's texts; ZERO_BIRTHS seeds.
NO REACH is not separated from instrument blindness beyond the pinned red (x10 moves the fixture at BRAIN_SEED);
no positive control is added, so that no amplitude enters this read.

## 4. Decision rule (fixed now)

- Denominator always 8. ZERO_BIRTHS and phi = 0 seeds count as no reach. An INSTRUMENT FAULT cell counts as
  failing; more than one faulted cell makes the read INCONCLUSIVE (no new seeds, no gain design on that basis).
- If REACH holds on at least 4 of 8 seeds in at least 2 of the 3 NEVER-SEEN cells: outcome "v1 reach not rare by the
  pre-registered bar". No gain is designed; G10 uses v1 with the corrected label (F5 record sec 7.1) and the zero arm
  beside every figure.
- Otherwise: "v1 reach rare by the pre-registered bar", and a gain design r2 may be drafted carrying every fold of
  v2 r1. No figure from this read may set or bound that gain: r2 states it was drafted after this read, fixes its
  gain from pool parameters alone before it sees any data, its gain formula is written before this read's per-seed
  figures are opened, and it is evaluated and confirmed on seeds disjoint from this read's seeds.
- Seeds where (b) moves and (a) does not, or the reverse, are listed and never rescored.
- Either way: no benefit claim. The seen and probe-seen cells are reported and never decide.

## 5. Runner and reds (before any run)

- Runner `tests/f5_v1_reach_read.py` (a driver, not a test module): one JSON per seed and cell, plus a `--read` mode
  run ONCE after all 48 rows. Its sha is pinned in the record before the first seed.
- Reds: arm repeatability (ZERO, V1, ZERO, V1); plant fields in every row; refuses any seed outside the claimed
  list; refuses a live home; no label read on R; (c) is `held_output`'s own answer (no new decision rule).
- Cost (lens B measured): 7-11 s per run including boot, about 10 min for 48. Cloud dev platform, stated per row.

## 6. Questions answered (p0 Q1-Q4)

- Q1: bar fixed before data, now on the never-seen cells only (A1) with the denominator fixed (A6).
- Q2: planting acceptable; the claim names planted births (A4).
- Q3: lens A: keep the answer descriptive, not a drive vector in the rule; lens B: the drive vector moves where
  features move. Folded: the rule reads (a) features only; (b) drives and (c) answer are both descriptive.
- Q4: the REACH-V1 label on every row and the "not rare" outcome name (A3); no figure feeds a gain (A2).

## 7. Lens folds (p0 310e7ddaa -> r1)

A1 never-seen cells decide (2 of 3); A2 no figure sets an r2 gain, no label read; A3 REACH-V1 label, outcome name;
A4 planted births named, driver-applied plant, row refusal; A5 ZERO, V1, ZERO, V1 repeatability; A6 denominator
and INCONCLUSIVE; A7 seeds pinned, excluded from r2; A8 no positive control, disclosed. B1 path growth/feed_readout;
B2 answer = respond, chat labels, descriptive; B3 drive vector read, descriptive (Q3 resolved above); B4 `_features`
is the test helper, posed_keys beside it; B5 one batch of 9 births; B6 episode count per cell; B7 phi/drive
functions, drive is a ceiling; B8 cost 7-11 s; B9 R without law block, feed swap restored in finally.

r1 -> r2 (A+B re-confirm on 4a8cefa82: A CONFIRM WITH CHANGES, B MATCHES WITH GAPS): ii.xor episode count (4) added;
fault unit = whole cell, counted over six cells; r2 gain formula written before per-seed figures open, evaluated on
disjoint seeds; substitute-seed exclusions restored; (a)/(b) disagreement seeds listed, never rescored. Seeds moved
9700-9707 -> 9640-9647 -> 9380-9387 (two board refusals; claimed line 176).

## 8. Runner pin (before the first claimed seed)

RUNNER-PIN (superseded by sec 8.1): tests/f5_v1_reach_read.py sha256 64a339789b1c30d31bf870e27fc1f63054d3faccde81f74a7927fda7e60900ed. Built at 87869292c (cc18aa35...), lens A+B build review CONFIRM
WITH CHANGES / MATCHES WITH GAPS, 7 findings folded: feed_restored compares values to a deep snapshot (red); REACH_COLUMNS
refusal when the zero swap would miss P's columns or reader order differs (red); REACH_R2_FAULT after make_brain; the
zero-births match is "needs a population with units"; a row with births and no instrument check is refused at read
(red); lines_median = statistics.median; each row's sha256 is appended to OUT/ROWS.sha256 as written and the read
refuses rows that differ from that log (red). Reds tests/test_f5_v1_reach_read.py: 12 pass; mutants (live-home check,
feed restore, seed check, rule 1 of 3, plant) each killed. Reds run cells only at BRAIN_SEED (9900); a mutant run
executed one cell at 9900 (already used). No claimed seed has run.

### 8.1 Re-pin after the A+B re-confirm (CONFIRM WITH CHANGES / MATCHES WITH GAPS, write path only)

RUNNER-PIN: tests/f5_v1_reach_read.py sha256 ebb54014c393fbf7715cdf2b1ceda6254dbfb3a17aa19e0bb362dded72e18e4c. Rows are written atomically (tmp + os.replace), then their
sha is appended to OUT/ROWS.sha256. On resume a logged row is skipped; a row on disk with no log line never entered the
record and is re-run on the same seed and cell (same rule as REACH_R2_FAULT); a logged row whose sha differs is refused
at --read. Red added (stub run_cell, no seed runs): 13 pass.

## 9. Sample size (P1)

Dated 2026-12-21, written AFTER the read (seeds 9380-9387 SPENT 2026-12-15, evidence f5-v1-reach-read-1215/). UNSIZED:
fixed n = 8, no power computed before the read. Reviewer C found that this file carried no P1 section, so
sample_size_gate read it as owing one (R-NO-SECTION). This section records the sizing as it was fixed before data in
secs 2-4; it adds no number that was chosen after the read, and it changes neither the outcome nor the decision rule.
Disclosed gap: no SD was measured and no power simulation was run before the claim. Cite the outcome as UNSIZED.

What this section cannot do (reviewer B, 2026-12-21): P1 item 3 allows a fixed count "only for a one-shot run, its power
stated before data". No power was stated before data, so this read is NOT P1-compliant. sample_size_gate passes this file
only because the fields are now written; nobody may cite the green gate as compliance. Per cell: "not rare" is an
observed count and stands as signed. A deciding cell below the bar at an unpowered count is INCONCLUSIVE, not a null:
ii.twin -> ii.xor (3 of 8, exact 95% interval 0.085 to 0.755) reads "not shown", never "no reach". Sizing corrections
from the signed RESULT, no rescoring: two independent never-seen cells, not three, so the outcome rests on ii.xor -> c1d
at 8/8; the cells had different chances to move (32 episodes per epoch where c1d is R, 4 elsewhere).

- One-shot (reason reconstructed on 2026-12-21 from sec 4; not stated before data): one fixed block of 8 brain seeds read
  once, because the outcome only chooses whether a gain design is drafted and no benefit claim rests on it.
- Measured SD: none. The per-cell outcome is a count of seeds with REACH (a binary per seed), and no pilot measured its
  spread before the claim; the probes at 9001/9002 (sec 7.1 of the F5 record) were two seeds, not an SD.
- Effect: REACH on at least 4 of 8 seeds in a NEVER-SEEN cell (sec 4), the smallest effect the rule reads. Power differs
  by cell (4 episodes per epoch for ii.xor and ii.twin, 32 for c1d; sec 3). RESULT.md discloses that c1d -> ii.xor gives
  the same rows as c1d -> ii.twin, so only 2 of the 3 deciding cells are independent.
- Target power: none set. Outcome rule (sec 4): "v1 reach not rare by the pre-registered bar" when that effect holds in
  at least 2 of the 3 NEVER-SEEN cells, otherwise "rare"; an INSTRUMENT FAULT cell counts as failing, and more than one
  faulted cell makes the read INCONCLUSIVE (0 cells faulted). The denominator is always 8; ZERO_BIRTHS and phi = 0 seeds
  count as no reach. With 8 seeds a cell whose true per-seed reach rate is p meets the bar with probability
  P(Binomial(8, p) >= 4); this was not computed before the read. The rule was met as written, but in substance on one
  clean never-seen cell (ii.xor -> c1d 8/8), since c1d -> ii.xor repeats c1d -> ii.twin's rows (the signed disclosure
  in f5-v1-reach-read-1215/RESULT.md).

Dated line 2026-12-21 (reviewers A and B, POST HOC: computed after the read; describes the rule, not the data). One cell reaches 4 of 8 with
probability .114 / .406 / .637 / .826 at per-seed reach .25 / .40 / .50 / .60. The 2-of-3 bar passes half the time at
.44, and 5% of the time at .27 (independent cells) or .19 (cells that move together). So "not rare" means roughly "per-seed
reach probably not below about .2 to .27". The same curve at other rates (B): P(at least 4 of 8) = .056 / .19 / .41 /
.64 at per-seed rate .2 / .3 / .4 / .5; at .2 a false "not rare" is between .009 and .056 depending on how the shared
seeds tie the cells; the clean pair's 8/8 gives a one-sided 95% lower bound of .69 on its per-seed rate. Standing limit (A): a P1 section written after the read is acceptable only when
its numbers were fixed before the data and are checkable in git, never under a benefit claim, and it keeps the "written
after the read" label.
- Looks: one. Spending: none (one look, no interim). Futility: none (one look). Cap: 8 seeds, 48 runs; a crash re-runs
  the same seed and cell, never a new seed (sec 2).
