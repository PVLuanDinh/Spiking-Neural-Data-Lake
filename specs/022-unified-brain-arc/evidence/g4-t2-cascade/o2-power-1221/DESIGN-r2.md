# G4 T2 O2: power run at N = 256 (c1dw.t64), design r0 -> r1 -> r2 (2026-12-21, pre-data)

r1 = r0 + the lens folds in section 11. r2 = r1 + the independent lens A and B folds in section 12; the body
(sections 2-10) is updated where section 12 says so, each change marked "(r2)". Where sections 11 and 12
differ, section 12 wins; where section 11 and sections 1-10 differ, the later of the two wins.

Status: design row r2. No counted run, no board seed. The smokes below are DEV, NOT COUNTED. Worktree
/home/user/wt-o2p, branch g4-o2-power (PR 127's O2 arm merged with G10's draft PR 140, c1dw).
Inputs: g10/larger-set/LARGER-SET-SIZING-O2-1221.md (r2), SELECTIVE-GROWN-READOUT-R0-1217.md sec 13-15,
O2-FOR-G10-LARGER-SET-1218.md, the pinned O2 text (docs/handoff/g4-o2-credit-gate-DRAFT-1205.md, sha a577f8d2..).
Runner: specs/022-unified-brain-arc/evidence/g4-t2-cascade/o2-power-1221/power.py.

## 1. Question
The sizing note settled the null side at N = 256: a decoy firing on >= 1/4 of the items stays under P_MAX
(worst cell 8.0e-5). The power side is still open. Does a label-informative unit firing on 1/4 of c1dw.t64's
256 teach items earn its label through the O2Gate as built, within the cap? The sizing note asks for this before
any counted O2 use on a large-item problem.

## 2. What a "1/4 unit" is on c1dw.t64
c1dw.t64 has 64 combos x 4 (p, q) = 256 teach items, 128 per label (GREET = p xor q = 0, GOAL = 1). The learner
traces all 9 responses.
- **Planted 1/4 unit (this row, dev).** The unit fires on a fixed set of m = 64 distinct teach items. Of these,
  round(f m) are in label K's a-set and the rest are drawn uniformly from the other items. The a-set is the
  K-items the learner misses (e_K = +1), so f is the unit's purity. The learner state is planted too:
  - a of K's 128 items have pred = a third label (e_K = +1);
  - b of the other label's 128 items have pred = K (e_K = -1);
  - all remaining items are answered correctly.
  No learner is built. The planted unit measures the gate's own power: the trace, the theta, the warm-up, the
  window, the floor and the cap, fed by a known spike/error relation.
- **Real (grown/learned) 1/4 unit.** This is a grown unit on a PC-X-style learner posed c1dw.t64.
  (r2, lens A 1: r0's "m in [48, 96]" and r1's "m in [64, 96] distinct items in the window" are replaced. A window
  holds W = 64 spikes, so window m cannot exceed 64, and the window's m conditions on passing the floor.)
  m is the size of the unit's spike set over ALL 256 teach items, computed from its code at window open (the unit's
  frozen links presented each teach item once, no teaching), label-free and fixed before the window traces. The
  1/4 band is m in [64, 96]. The unit is label-informative for K if its purity at window open is >= f* (r2: f* = 0.9,
  sec 12). Purity is the fraction of that spike set whose (target, pred) at window open give e_K = +1, pred read
  from the learner at window open.
- **Which counts.** Only real units count toward the claim "O2 can certify units on c1dw". The planted curve is an
  instrument calibration and never counts. Its job is to (i) fix the grid and the f* candidates before any real
  run, and (ii) give the red: if planted power is ~0 at a state, no real run at that state can read as a mechanism
  verdict (it reads NOT READ, sec 7). Building the real-unit path needs a code change outside this row:
  - run_cell is pinned to PROBLEM = c1d;
  - c1dw is solo-home;
  - the arm's budget is set per id.
  That change is listed under sec 9, not built.

## 3. Power estimate
- **Planted.** Power(a, b, m, f) = the fraction of independent runs in which the lone admitted unit is ADOPTED
  with K among its earned labels at a review, with min_items = floor applied. Each run has its own a-set, b-set,
  unit item set and per-epoch presentation orders (an independent dev stream per run), so the counts are binomial.
  Reported as k/n with a two-sided CP 98 % interval (1 % each tail). Wrong-label earns (any earned label != K) are
  reported beside it. (r2, lens A 6) Success = K earned AND no wrong label earned AND distinct items >= floor; any
  wrong-label earn in a planted run makes the run NOT READ. (r2, lens A 2) Each cell runs in two phases: aligned
  (the window opens at an epoch boundary) and random (it opens phi ~ U{0..255} turns before one). One unit per gate copies PC-X's one-at-a-time admission, so no extension round fires and
  each unit gets one window.
- **Real (counted, later).** Power = (informative 1/4 units adopted on K within the cap) / (informative 1/4 units
  admitted), pooled over seeds, with the seed as the cluster: report the per-seed spread and use a
  cluster-bootstrap or a per-seed binomial, not a pooled binomial. (r2, lens A 3) The run is paired with o2_sham on
  the same seeds; it is NOT READ if the sham earn rate exceeds P_MAX.

## 4. P_MAX recomputed for c1dw
P_MAX = 0.01 / (labels x windows). The gate traces len(learner.responses) = 9 labels on the canonical incumbent
(not c1dw's 2 targets), and O2_WINDOWS = 3. So P_MAX = 0.01 / 27 = 3.7e-4, the same as c1d. If the learner's
response set changes, P_MAX is recomputed. The 3-window bound stays conservative while PC-X gives one window per
unit.

## 5. Grid (b in the sweep), decoys
- **States (a, b)**, with a, b <= 128:
  - b sweep at a = N/2: (128, 0), (128, 64), (128, 128);
  - other states: (96, 32), (64, 0), (64, 64).
  (128, 0) is the start state. pred is never K, so ebar_K ~ 0.5, and it is the hardest state for power.
- **m** in {48, 64, 96}; **f** in {1.0, 0.95, 0.9, 0.85, 0.8, 0.7, 0.5}. Infeasible cells (round(f m) > a) are
  skipped. That leaves 114 cells.
- **Floor** 64 distinct items. This is the sizing note's m_min, bracketed in (48, 64] and not exact. The cap is 1
  epoch by O2 7.3's written rule (64 / (256 / 4) = 1), counted from the first traced turn. (r2: both adopted on lens
  A's recommendation, sec 12. Floor = W: a window reaches 64 distinct items only if it opens at an epoch boundary
  and each epoch teaches every item once; see the phase rule, sec 7, and the random-phase smoke, sec 12.)
- **Phase (r2).** Every cell runs aligned and random-phase (sec 3).
- **Decoys (null side, owed before any counted use):** >= 200,000 independent decoys per cell (the sizing note's
  form: own item set, own orders, own ebar), at the frozen theta and the chosen floor and cap. The b sweep is the
  same (a, b) set plus the sizing grid's cells, with m from 48 to 128. This row does not rerun the null. It
  inherits null_v2's N = 256 result, which used the same gate algebra but no cap or floor. The decoy run must be
  repeated through the gate as built (or a vectorised copy checked equal to it on >= 10^3 draws) with the frozen
  cap and floor. (r2, lens A 5) If a vectorised copy is used and its equality check is not run or fails, the null
  side is NOT READ.

## 6. Pass rule
- The only numeric power target in an existing doc is the pinned O2 text, section 7 item 3: "the cap is set to
  the smallest epoch count at which such a unit earns with probability >= 0.9 at rate 1/4". That target sets the
  CAP, at "the planted case's measured strength".
- Whether 0.9 is also this run's pass bar, and at which state and purity, is OPEN for the lenses (sec 8). No
  target is invented here.
- Proposed structure (lenses to accept or change): PASS iff the CP lower bound of power >= target at every
  pre-named (a, b) state, at m = 64, at purity f*, with the null side holding at the same floor and cap
  (worst-cell CP99 upper <= P_MAX at >= 200k decoys).
- **(r2, adopted on lens A's recommendation)** Planted PASS iff the CP98 lower bound of success >= 0.9 at f* = 0.9,
  m = 64, at every pre-named state except the start state (128, 0), which is reported, not required. This builder
  reads the bar on the aligned phase, the only phase a real run may read in (sec 7); the random-phase power is
  reported beside it. That reading is the builder's, flagged for the next lens (sec 12).
- The real-side bar stays OPEN for the owner (an estimate with an interval, or a lower bar).

## 7. Stop rules and NOT READ
- **Stop.** The design is frozen before the counted run: grid, floor, cap, target, f* and seeds. There are no
  interim looks and no added cells after data. A planted run is a single pass at its pre-set n. Any change is a
  dated amendment with a new design row.
- **NOT READ (planted)** if any of these holds:
  - the floor-in-gate check fails (the floored rule != the gate's own floor on the CHECK runs);
  - any unit is still on probation at the run's end (the cap or the review schedule did not close it);
  - the gate constants differ from the frozen ones (theta 0.2875, T = W = 64, warm 256, O2 text sha);
  - the item set is not c1dw.t64's teach split;
  - (r2, lens A 6) any wrong-label earn;
  - (r2, lens B 3) the runner's own asserts fail before the JSON is written: frozen constants, no unit still on
    probation, the sanity reds (aligned f = 1, m = 64 earns n/n in every state; f = 0.5 at (128, 0) earns 0/n);
  - (r2, lens B 1) the review-schedule check fails (m >= 64 outcomes with a review every EPOCHS = 40 epochs differ
    from the per-epoch review).
- **NOT READ (real, later)** if any of these holds:
  - fewer than the pre-set number of informative 1/4 units are admitted (power undefined);
  - the null side is not run or fails at the same floor and cap;
  - the planted power at the run's measured state is below target (an instrument miss, not a learner verdict);
  - a board seed is read without the written go;
  - (r2, lens A 2) the unit's first traced turn is not at an epoch boundary, or an epoch in its window did not
    teach all 256 items once;
  - (r2, lens A 3) o2_sham on the same seeds earns at a rate > P_MAX;
  - (r2, lens A 4) the measured state cannot be mapped: (a, b) is measured at window open; the planted power used
    is the lowest among grid states with a >= a_meas and b <= b_meas; with no such grid state, NOT READ;
  - (r2, lens A 5) the null uses a vectorised copy whose equality check (>= 10^3 draws) was not run or failed;
  - (r2) the run started in the start state (128, 0) (reported, not required, so not readable there).

## 8. OPEN values (for the owner / lenses) -- r2: see sec 12.3 for the values adopted
1. The power target, and whether O2 7.3's 0.9 applies as this run's bar.
2. f*: the purity that makes a real unit "informative".
3. Which (a, b) states the bar must hold at, and whether the start state (128, 0) is required.
4. The floor (64 by the sizing bracket, not exact) and the cap (1 epoch by the written rule).
5. n per planted cell for the counted planted curve. Proposed: n = 1000 (CP98 half-width <= ~0.03 near 0.9).

## 9. What a counted run would need
- **Planted:** no learner and no board seed. n = 1000 per cell x 114 cells takes ~75 s on 4 cores
  (r1 smoke: 400 per cell, 1 phase, wall_s 31.7 in smoke-dev-400.json). (r2) The r2 runner runs two phases
  plus the review-schedule check: 400 per cell took wall_s 115.2 (smoke-dev-r2.json), so n = 1000 is ~5 min.
- **Null at the frozen floor and cap:** 200k per cell. Sizing null_v2 ran ~ minutes per cell vectorised; through
  the gate as built it is ~10 ms per decoy, so 200k is ~33 min per cell on 4 cores. That is over the 10 min
  budget, so a vectorised copy checked equal to the gate is needed.
- **Real units:**
  - run_cell posing c1dw.t64 (not built: PROBLEM is c1d, solo home, budget);
  - a seed block from the board with the written go (count OPEN; cluster-level power needs >= 8 seeds by the PC-X
    habit);
  - runtime per seed unmeasured. c1d PORT budget 2 took 17 s; c1dw has 8x the items per epoch.

## 10. Smoke (DEV, NOT COUNTED; smoke-dev-400.json; n = 400 per cell; cap 1; floor 64) -- r1, aligned phase only;
r2's two-phase smoke is in sec 12.4
- **m = 64, power with the floor:**

  | (a, b) | f = 1.0 | 0.95 | 0.9 | 0.85 | 0.8 | 0.7 | 0.5 |
  |---|---|---|---|---|---|---|---|
  | (128, 0) start | 1.000 | 0.588 | 0.003 | 0 | 0 | 0 | 0 |
  | (128, 64) | 1.000 | 1.000 | 1.000 | 0.955 | 0.465 | 0.003 | 0 |
  | (128, 128) | 1.000 | 1.000 | 1.000 | 1.000 | 0.998 | 0.133 | 0 |
  | (96, 32) | 1.000 | 1.000 | 1.000 | 1.000 | 0.940 | 0.035 | 0 |
  | (64, 0) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.540 | 0 |
  | (64, 64) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.007 |

- **The mean trace at close** is r_K ~ 0.634 (f - g - ebar_K). At the start state a pure 1/4 unit closes at
  0.319 +- 0.006 against theta 0.2875. The margin is thin, and purity 0.9 already fails.
- **m = 48:** 0 earns with the floor at 64 in every state. Without the floor, 80-84 % earn when f = 1. The floor,
  not theta, removes sub-1/4 units. (r1, lens B 1: the other 16-20 % are a cap artefact, not theta.)
- **m = 64 reaching 64 distinct items** depends on WARM = 256 = N. Tracing starts at an epoch boundary, so the
  first 64 spikes are one epoch's 64 distinct items. For c1dw.t128 (N = 512) this alignment does not hold.
- **No wrong-label earn** in any cell. No unit is still on probation.
- **Reading (dev):** the gate CAN certify a 1/4 unit at N = 256, but only a near-pure one while the learner misses
  all of K (start state). Power rises as the learner moves off the start state (ebar_K falls) or b grows. Whether
  real grown units reach f >= 0.95 at the start state is the real-unit run's question.

## 11. Lens folds (r1, 2026-12-21)
**How the lenses ran (stated plainly).** The brief asked for two independent reviewer subagents. This builder
had no subagent tool. A headless `claude -p` launch failed: the CLI is not signed in inside the container. So
lens A and lens B below were run by the builder as two separate passes over r0 and the runner. They are NOT
independent reviews. An independent A+B pass on r1 is owed before any freeze.

**Lens B (code as built): CONFIRM WITH CHANGES.** Folded:
1. Cap boundary.
   - What happens: the cap counts from the first traced turn (`turns - start_turn >= cap * n_turns`). An m = 48
     unit whose first spike is the first turn after the warm-up is closed at the next epoch-end review with
     n = 48 < T, and is pruned. This gives 7/40 in a debug pass and the 16-20 % non-earns without the floor.
   - What it means: the cap has no effect at m >= 64 (W is reached inside the first traced epoch). At m < 64 it
     cuts some windows short of T. Gate behaviour as built, recorded, not changed.
2. RNG key: `int(f * 100)` changed to `round(f * 100)` (float-truncation safety). Smoke re-run: same values on
   this grid.
3. Floor-in-gate check: CHECK raised from 10 to 40 runs per cell (it compares the floored rule with the gate's own
   floor). It passed on all 114 cells.
4. Checked and correct:
   - one gate per unit, so no extension;
   - `gate.turn(item, spikes, target, pred)` is the path `_teach` takes;
   - targets: GREET index 0, GOAL index 2, the miss label INTEROCEPT index 1;
   - two-sided CP 98 % (`beta.ppf(0.01, k, n-k+1)`, `beta.ppf(0.99, k+1, n-k)`);
   - the item set is c1dw.t64's 256 teach items from spent fixture seed 10580;
   - no board seed is read; gate `seed` only sets the sham lag (unused in "o2");
   - `still_on_probation` is 0 on every cell (3 epochs run: warm, the window, one spare).
5. Limits, not bugs:
   - the planted pred is frozen per item, while a real learner's pred moves inside the window;
   - every run shares one item partition. Harmless here, because only (target, pred, spike) enter the gate.

**Lens A (design / statistics): CONFIRM WITH CHANGES.** Folded:
1. Band vs floor. r0's real-unit 1/4 band [48, 96] includes units that the floor (64) refuses by construction.
   - r1: the band is m in [64, 96] distinct items in the window. Units with 48 <= m < 64 are reported separately
     as "below floor" and never enter the power denominator.
2. The power bar's state. The smoke's binding case is the start state (128, 0): power is 1.0 at f = 1 and 0.59 at
   f = 0.95. Planted r_K at close is 0.319 +- 0.006 against theta 0.2875. Whether the bar must hold at the start
   state is the decisive OPEN value (sec 8.3). It is not a detail.
3. The 0.9 citation. O2 7.3's ">= 0.9 at rate 1/4" sets the CAP, at "the planted case's measured strength".
   - At N = 256, cap = 1 meets that rule at f = 1 in every state (power 1.000, CP98 lower 0.989).
   - Using 0.9 as the power PASS bar is a separate decision and stays OPEN.
4. Family-wise null (as null.py does). Report the expected false earns per row = D_max x 9 x the worst-cell CP99
   upper at the frozen floor and cap. The null side's per-(unit, label) bound alone is not the row-level risk.
5. Added NOT READ (planted): the sanity reds of the run itself fail. These are:
   - f = 1, m = 64 must earn at CP98 lower >= the target in every state;
   - f = 0.5 at (128, 0) (a chance-purity unit) must earn 0/n.
   The red fails if either does not hold. The smoke meets both (400/400 everywhere; 0/400).
6. Missing worst case for power. The planted states hold pred fixed. Add to the counted planted grid one drifting
   state: a falls from 128 to 64 linearly across the window (the learner improving mid-window, so ebar lags).
   The smoke does not cover it. It is required before the counted planted pass.
7. Multiplicity. The bar is "every pre-named state", read on CP98 lower bounds per cell, which is conservative.
   No further correction.

**OPEN values after r1** (sec 8 restated):
- the power target, and whether 0.9 applies as this run's bar;
- f*;
- whether the start state is required;
- the floor (64, bracketed) and the cap (1, by the written rule; inert at m >= 64);
- planted n (proposed 1000);
- the real-unit seed count (proposed >= 8, board with written go).

**Build fold (r1).** The R-SEL-4 static red, which scans for scripts that reach the O2 arm, flagged power.py. It is
added to that red's allowlist beside the fixture's measure.py, as b31c6ba06 did for measure.py. The O2 reds pass:
17 tests.

## 12. r2 folds (independent lenses A and B, 2026-12-21)
**How the lenses ran.** Two independent reviewer passes (lens A: design / statistics; lens B: code as built) were
run on r1 and the runner. Both returned CONFIRM WITH CHANGES. This closes the "independent A+B pass owed" item of
sec 11. The owner's OPEN-value decisions below follow the project's standing rule "decisions proceed as the
reviewers recommend"; each is marked "adopted on lens A's recommendation". The real-side bar and the real-unit
seed count are not covered by that rule here and stay OPEN.

### 12.1 Lens A (design / statistics): CONFIRM WITH CHANGES. Folded:
1. (HIGH) Real-unit band. "m in [64, 96] distinct items in the window" (r1) is unmeasurable (a window holds W = 64
   spikes) and conditions on passing the floor. Fix, body sec 2: m is the unit's spike set over all 256 teach
   items, computed from its code at window open, label-free. Band m in [64, 96]. Done (design).
2. (HIGH) Floor = W and phase. A unit reaches 64 distinct items only if its window starts at an epoch boundary and
   each item is taught once per epoch. Fix: planted runs get a random-phase variant (phi ~ U{0..255} turns of a
   partial epoch before the epochs, so the window opens phi turns before a boundary) and its power is reported
   (12.4); NOT READ (real) if the first traced turn is not at an epoch boundary or an epoch did not teach all 256
   items (sec 7). Done (runner + design). The random-phase smoke confirms the finding (12.4).
3. (MED) The real-unit run needs o2_sham on the same seeds; NOT READ if the sham earn rate > P_MAX. Done (sec 3,
   sec 7). Not built (the real path is not built, sec 9).
4. (MED) Freeze the mapping measured (a, b) -> grid: measure (a, b) at window open; use the lowest planted power
   among grid states with a >= a_meas and b <= b_meas (power falls with a and rises with b, so this is the
   conservative neighbour). Done (sec 7).
5. (MED) A vectorised null copy must pass the equality check (>= 10^3 draws) or the null is NOT READ. Done (sec 5,
   sec 7).
6. (LOW) Estimand: success = K earned AND no wrong label (AND distinct items >= floor); NOT READ (planted) on any
   wrong-label earn. Done (runner: `success`, `power`, `cp98_lo/hi` are on this estimand; `not_read` red).
7. (LOW) P_MAX = 0.01/27 kept. Done (no change).

### 12.2 Lens B (code as built): CONFIRM WITH CHANGES. Folded:
1. (MED) power.py reviews every epoch; run_cell reviews every EPOCHS = 40 epochs. Docstring reworded to "the gate as
   built, with a review at every epoch end (this row's cap semantics)". Added a check: REVIEW_CHECK = 8 runs per
   m >= 64 cell, per phase, are re-run with a review every 40 epochs and must give the same state, earned labels
   and distinct items. It passed on all 1152 checked runs (72 cells x 2 phases x 8). m = 48 is not checked: there
   the cap binds under a per-epoch review and not under run_cell's (sec 11, lens B 1). Done.
2. (LOW) Loop length uses ceil(WARM / n) + cap + 1, and the `not_read` red fails if WARM % 256 != 0 (aligned phase
   undefined). Done.
3. (LOW) main asserts before writing the JSON: frozen constants (theta 0.2875, T = W = 64, warm 256),
   still_on_probation == 0 in every cell, no wrong-label earn, sanity reds (aligned f = 1, m = 64 earns n/n in
   every state; f = 0.5 at (128, 0) earns 0/n in both phases). Done (`not_read()`; meta records the empty list).
4. (LOW) `items()` asserts 256 distinct item keys; the docstring notes the item tuple stands in for the reader
   text a real run keys on. Done.
6. (cosmetic) Sec 9's "29 s" replaced by the measured wall_s (31.7 r1; 115.2 r2). Done.

### 12.3 OPEN values after r2
Adopted on lens A's recommendation (owner rule "decisions proceed as the reviewers recommend"):
- **Planted target 0.9, read on the CP98 lower bound, at f*.** Adopted on lens A's recommendation.
- **f* = 0.9.** Adopted on lens A's recommendation. Justification from what "informative" means, not from the curve:
  a unit is informative for K when its spike tells you the learner is missing K. At f = 0.9, 9 of 10 spikes fall
  on K-misses; at the start state (half the items are K-misses) that is odds 9:1 against a base of 1:1, so a
  spike carries an odds ratio >= 9 for a K miss. Below that, a tenth or more of the unit's firing is off-target and
  it is better called partly informative. (Wording of the justification: this builder's.)
- **Start state (128, 0): reported, not required.** Adopted on lens A's recommendation. A real run whose window
  opens there is NOT READ (sec 7).
- **Floor 64.** Adopted on lens A's recommendation.
- **Cap 1 epoch.** Adopted on lens A's recommendation.
- **Planted n = 1000 per cell.** Adopted on lens A's recommendation.

Still OPEN:
- **Real-unit seed count.** Lens A recommends 8 seeds plus a minimum informative-unit count, else NOT READ. It stays
  OPEN until the per-seed time and the informative units per seed are measured (neither is: the real path is not
  built).
- **Real-side bar.** OPEN for the owner: an estimate with an interval, or a lower bar than the planted one.
- **Phase of the planted bar (builder's reading, for the next lens).** The bar above is read on the aligned phase,
  because a real run is NOT READ unless its window opens at an epoch boundary. The random-phase power is reported
  only. If a lens wants the bar on the random phase, the planted pass fails everywhere at floor 64 (12.4).

**Disclosure.** The smoke curves (r1 sec 10, and r2 12.4) were read before f*, the target and the start-state rule
were adopted. The adopted values follow lens A's recommendations, which were written after the r1 smoke was
public in this design; they are not blind to it.

### 12.4 Smoke r2 (DEV, NOT COUNTED; smoke-dev-r2.json; n = 400 per cell per phase; cap 1; floor 64)
Runner as of this commit; wall_s 115.2 on 4 cores; `not_read` = [] (all asserts passed); floor-in-gate check (40 per
cell) and review-schedule check (8 per m >= 64 cell) passed in every cell; no wrong-label earn; no unit still on
probation. The aligned phase reproduces r1's smoke-dev-400.json exactly (same dev stream; success = earn_k_floor in
every cell, as no wrong label earned). smoke-dev-400.json is kept.

- **m = 64, success power, random phase:**

  | (a, b) | f = 1.0 | 0.95 | 0.9 | 0.85 | 0.8 | 0.7 | 0.5 |
  |---|---|---|---|---|---|---|---|
  | (128, 0) start | 0.045 | 0.025 | 0.000 | 0 | 0 | 0 | 0 |
  | (128, 64) | 0.030 | 0.025 | 0.040 | 0.020 | 0.013 | 0 | 0 |
  | (128, 128) | 0.025 | 0.033 | 0.022 | 0.028 | 0.020 | 0 | 0 |
  | (96, 32) | 0.015 | 0.005 | 0.035 | 0.030 | 0.033 | 0.007 | 0 |
  | (64, 0) | 0.020 | 0.020 | 0.022 | 0.043 | 0.022 | 0.015 | 0 |
  | (64, 64) | 0.020 | 0.018 | 0.037 | 0.035 | 0.018 | 0.022 | 0 |

  Without the floor every f >= 0.9 cell outside the start state earns K 400/400 in the random phase; the median
  distinct items in the window is 52-53. So the floor (= W), not theta, removes them: a window that opens mid-epoch
  spans two epochs and repeats items. Lens A 2's finding holds, and is large.
- **m = 96, random phase:** f = 1.0 power 0.31-0.42; f = 0.9 power 0.003 (start), 0.35-0.38 elsewhere.
- **m = 64, aligned phase:** as r1 sec 10 (start state f = 0.9: 0.003; every other state f = 0.9: 1.000, CP98 lower
  0.989).
- **Against the adopted bar (dev reading, NOT COUNTED):** aligned phase, f* = 0.9, m = 64: CP98 lower 0.989 >= 0.9 in
  all five required states; the start state (reported) is 0.003. Random phase: < 0.05 in every state.
- **m = 48:** 0 in every cell and both phases (floor).

### 12.5 What a counted run needs (r2)
- **Planted:** the r2 runner at n = 1000 per cell (~5 min), plus the drifting state of sec 11 lens A 6 (still not
  built), on a fresh dev stream tag named before the run. No learner, no board seed.
- **Null:** through the gate as built, or a vectorised copy checked equal on >= 10^3 draws, at floor 64 and cap 1,
  >= 200k decoys per cell; family-wise expected false earns reported (sec 11 lens A 4).
- **Real units:** run_cell posing c1dw.t64 (not built); m and purity computed from the unit's code at window open
  over all 256 items; phase alignment checked (first traced turn at an epoch boundary, every epoch teaching all 256
  items); o2_sham on the same seeds; the (a, b) -> grid mapping of sec 7; a board seed block with the written go;
  the seed count and the real-side bar decided (OPEN).

## 13. Note received 2026-12-21 (G10 red-7 probe, lens B)
c1d, ac1d, ii.twin, i.S0C1 and i.S1C1 are word-level CAPACITY ids but linearly separable on the posed reader's
256-wide rank code. Any "the posed reader needed growth" reading of a c1dw real-unit run must check c1dw's
separability on that code first; a separable problem gives O2 earns without implying growth was needed.
