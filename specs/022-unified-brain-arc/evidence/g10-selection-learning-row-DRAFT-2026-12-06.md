# G10 rung C, selection-learning row: DRAFT r1 (2026-12-06), text only, nothing built or run

r1 folds A+B 20:05Z (items 1-7) into r0 (PR 28 1483d74d, whose corrections, code read, S0-first order, forgetting
split and O1 answer both confirmed).

Owner goal (Luan, 19:18Z, verbatim): "So it can pick its collection of neurons, with every loop the neuron count
grows, the brain should be able to pick the neuron sets that would help solve a new problem set, if the problem
cannot be solved with existing neurons then it will grow more neurons to do so".

Sources: the research note /mnt/project-files/selection-learning-research-2026-12-06.md (5 webgrab rounds, 23
sources, 18 of them abstracts only, one debate round). It recommends one measurement before any mechanism text;
this row adopts that order. Composition criteria r3 + dated amendment 1 (PR 28 ad0560ca), section 2a and the
order (G3 band stop -> band in the G10 stack -> THIS row -> multi-problem carry -> judged C1 -> C2).

## 1. The gap, stated with the project's own numbers (corrects the research note's framing)

- **Arm path (cell `a`, no protection mask).** TARGETED 64 runs: latency-lifting units exist in 51 runs; the
  learner solved 3 (arm-path look, PR 28 abf0b65d; 128-run latency read 01dfe2f3). N-B (PR 28 24616848): the lift
  comes at the last admission in 42 of 64; growth then stops; the lifting units' outputs rise in 39 of 43 to a
  near-mirror answer bias, the two answers' items in the ratio 0.882 : 1.0; max |grown out| above w_max 4.0 on
  64 of 64.
- **The 7x figure is a different line.** It is the testbed's `combined` cost on reused words with NO growth
  (amendment 4, signed 19:49Z Dec 5). It is not the arm-path learner and not caused by grown units. The research
  note's cause D (protection mask freezes needed links) can bear on the 7x line only. It cannot explain the
  arm-path figure: cell `a` holds no mask (`ARM_CELL = "a"`, `g10_shared_weights`; checked in the code).

## 2. What the rule does today (read from the code, PR 44 head 33b7fb8d)

- `InteractionLearner.interact` with a taught label deposits d = +1 on the TARGET neuron on every trial, right or
  wrong, and d = -1 on the learner's own answer when it is wrong (`interaction_learning.py:627-629`). There is no
  expected-reward term: the "reward" is not centred.
- A grown unit's output to label li changes only when the unit fires: out[li] += lr x d x a_plus x
  exp(-(t_post_g - t) / tau_plus), with t its latency, t_post_g 13, tau_plus 8, lr 0.06, a_plus 1, then the sign
  clip (and the band clip when the population's bound is on) (`posed_problem.chat_grown_deposit`). With the stack
  on, d is first scaled by `stack.pre_gain(li)`.
- **Consequence, a prediction not a measurement:** a unit that fires on all four items, with latencies one step
  apart, deposits on every target in the ratio exp(-1/8) = 0.882 per step. Under uncentred +1 on every target,
  that grows both answers' outputs. The only item contrast is one latency step. This matches N-B's measured
  0.882 : 1.0 ratio to three places. It points to causes A and B below. It does not separate them: that is the
  job of step S0.

## 3. Step S0: the logging look (report only, no seed spent, first)

Replay the 64 TARGETED N-B runs (seeds 9922, 9923, SPENT) on PR 44 c3c461e5, the tree they ran on, with an
instrument overlay that only records. This uses the latency look's method: scratch worktree, overlay only, an
identity red first (row digests equal to the stored rows, else the look stops). Nothing new is taught. Per
deposit onto a grown unit's output it records: run, admission, trial, item, label li, d, the unit's latency t,
eligibility e, delta, clip applied (sign, band), out before and after.

It separates the research note's causes. Each one is decided by a rule written now:

| Cause | Measure on the logged deposits | Supported when |
|---|---|---|
| A. Candidates barely fire on the new items, or fire on all items alike | per lifting unit: firing set over the 4 items and summed e per item | lifting units fire on all 4 items in most runs and the per-item e spread is one latency step or less |
| B. Uncentred reward (Fremaux et al. 2010) | per unit and label: split of the summed delta into N x mean(d) x mean(e) (mean term) and N x cov(d, e) (covariance term), over that unit's deposits | the mean term is larger than the covariance term in absolute value on most lifting units |
| C. An old strong answer wins every trial | share of trials won by the label that led before the admission; out growth on the correct label when it does | that label wins more than half of the trials after the lift |
| D. Mask freezes needed links | mask state at every deposit | any mask is set (expected none on cell `a`; if none, D is ruled out for this figure) |
| E. Weights at a bound, or trace shorter than the delay | share of deposits clipped (sign, band); reward delay (0 in `interact`) against tau_plus | more than half of the lifting units' deposits are clipped |
| F. "Usable" needs signs the readout cannot take (research item 0) | "free" = the latency look's lift read (`g10_latency_look.unit_lifts`: an exact witness on the lift keys, weight-free, so no sign enters). Constrained = the same keys with each grown unit's output restricted to its Dale sign (out >= 0 for every E unit), read by the band LP | lift present on the free read but absent on the sign-constrained read in most runs |

Several causes may be supported at once. All are reported. None is credited as THE cause without its
intervention (S1).

**A and B are expected "supported" by construction (A+B fold 1).** Lifting units fire on all four items (latency
look, 128-run read), and d is +1 on every target, so the mean term is large by design. Their rows therefore do not
discriminate. A supported cause claims nothing until its S1 arm moves the result.

**Beside S0, not after S1 (fold 2): PLANTED-TRAINED on item units.** The C1 fixture with DELTA's one-item detector
units planted (amendment 1, D1), outputs starting at zero and learned by today's rule with the band on. If it solves
C1 targets at 0 new units within B, cause B's S1 is off rung C's critical path (the rule already learns over item
units; the arm-path failure is then the unit source, cause A). If it fails, B's S1 stays on the path. Runs only on
pairs that DELTA serves (D4); if DELTA serves none, it runs on the one-part reuse fixture (r2).

## 4. Step S1: one intervention per supported cause (written now, each run only after S0 and an A+B confirm)

- **B supported -> two arms, each judged alone (fold 3)** on the same 64 spent runs (paired, no new seed):
  - **1a error-gated:** +1 on the target only when the learner's answer is wrong, plus today's -1 on the wrong
    answer. Red: restoring the uncentred +1 on every target brings the bias back.
  - **1b global centring:** d minus a running per-label mean of d. Red: removing the centring (d as today) brings
    the bias back.
  - **Adoption rule, written now:** both pass -> adopt 1a (no new state). One passes -> adopt that one. Neither ->
    arm 2, a per-stimulus learned critic (P1: never a lookup table), which needs its own design text; its red is "a
    global baseline in place of the per-stimulus one brings the bias back" (a red for the critic only), control =
    shuffled critic stimulus labels.
- **A supported -> not this row.** It is a unit-source problem: units that fire on all items carry only latency
  contrast. It goes to G3's unit-source design row with S0's numbers.
- **C supported -> forced-answer check.** Force the correct answer's post spike for N trials. Candidate-to-correct
  outputs must grow. Red: forcing a wrong answer must not.
- **E supported -> the band row (G3, PR 52) already owns it.**
- **F supported -> the C1 proofs must be re-read with sign-constrained outputs** before any C1 claim.
- **Every S1 arm (fold 4):** band ON (`out_band` plus the band-keyed stop). Same primary for all arms: runs with
  the lift learned, out of the runs with a lift (today 3 of 51). Same red set: the arm's own red above, plus the
  untouched rule on the same runs. Max |grown out| is reported beside every result.

## 5. Step S2: select first, grow only if needed

- **The brain's grow rule under test is the band-keyed stop (fold 6).** GrowthLoop runs `diagnose` inside the
  loop (G3, stop_rule="band"): SEPARABLE in band = reuse can reach the problem, no growth; CAPACITY = grow. So the
  certificate is not only the instrument's judge; it is the step the brain runs. (r0 said "not something the brain
  computes": corrected.) It is the performance-based test of the literature (DEN, MNTDP, Mendez & Eaton), made exact.
- **A critic plateau is NOT adopted here.** It is a new mechanism with P8 costs. It enters only as a scalable
  stand-in if the LP cannot scale to the brain's size, is judged by how often its grow or no-grow call agrees with
  the certificate's, and gets its own criteria text after S1.
- **Agreement read (only if a stand-in is ever proposed):** its call against the certificate's, per problem.
- **Reds:** a problem solvable only by combining existing units must not grow. A problem no existing set solves
  must grow. **A slow-but-solvable problem must not grow** (the 7x guard). Control: a random grow or no-grow call at
  the same rate (tests the decision, not the growth).
- **Zero forgetting: half structural, half by the posed fork.** Rung C pins NEW answer labels, and `out_eligible`
  restricts grown-output deposits to the new labels, so reusing an old unit never writes its outputs to old
  labels. That half is structural. The other half is not: when the learner answers a Q item with an OLD label, the
  d = -1 deposit lands on that old label neuron's own input weights (`interact`, line 629). That path is guarded by
  r2's zero-loss mechanism (the posed fork, every earlier problem held, discarded trials reported), not by this
  row. Red for the structural half: open `out_eligible` to the old labels; forgetting must then appear on the
  re-test of every earlier problem (proves the re-test is sensitive).

## 6. Not adopted now

- **Excitability bias on the chosen set** (Yiu 2014, Rashid 2016, Cai 2016): an analogy only. If ever proposed:
  reds are a random set of the same size and the same added activity on matched silent units.
- **Context gating** (Masse 2018): needs task identity and is chosen at random. Luan's goal needs a chosen set.

## 7. Composition evidence (maps the research note's CTrL point onto rung C)

CTrL's S- stream (the first task again, less data) is rung C's reused-words case. Its per-unit neuter is rung C's
PARTIAL arm and proof 3 (drop one part's units: Q must fall to CAPACITY). Its S-pl stream is SHAM-CARRIED (no
recipe). Nothing new is needed for this point.

## 8. O1: does rung C's grow step use the same mechanism as T131's growth row?

Recommendation: **one reader half, two unit sources**, adopted only after a port-equivalence red.
- T131's growth row (PR 46 0b4587d8) widens the reader with a new line for a first-seen label
  (`EventCodeLearner.widen` + T117a `join_fed_unit`). That adds a reader input, not a new nonlinear feature.
- Rung C grows because the certificate says CAPACITY: no readout over the existing features can solve Q. Only a
  new nonlinear feature breaks that, which is G3's grown threshold unit. A joined copy of an existing line does not
  break CAPACITY.
- So the unit SOURCE differs: G3's grown unit for rung C, join-fed for T131. The READER half can be one mechanism
  (P2, D's view): a grown unit's output reaches the reader through `widen` instead of the `_g9_context` port.
- Gate before adopting: a red that a grown unit attached by `widen` reads every item identically to the same unit
  on the `_g9_context` port (same latencies, same drives, same `route_text`). Until it passes, rung C keeps the port.

## 9. Order and what this row needs

1. A+B confirm r0 (debate round).
2. S0 build (overlay instrument on PR 44, identity red first), A+B confirm, replay once, result note.
3. S1 row for each supported cause, its own criteria, A+B.
4. S2 after S1, on the C1 fixture with PLANTED-TRAINED's gate (r2).

## Sample size (P1)

- Measured SD: none. S0 is a deterministic replay of 64 spent runs; it has no sampling.
- Effect: S1's primary is runs with the lift learned; smallest effect of interest PROVISIONAL at 10 of 51 runs over
  today's 3. It is re-stated on S0's numbers, by dated line, before any S1 run (fold 7).
- Target: set after S0; first guess the same 64 runs replayed per arm (paired, no new seed).
- Looks: one per step. Spending: none. Futility: none. Cap: 64 runs (the spent set) for S0 and S1.

## Dated line 2026-12-06 ~20:45Z: S0 first run stopped, one re-run after A+B's fixes (disclosed)

- First run: build PR 44 b5234a42, started ~20:30Z (A+B accepted the early start). It was stopped at ~20:40Z
  after A+B asked for fixes (20:32Z). It had written 4 rows. The identity verdict on the 3 rows checked was
  byte-identical 3 of 3. Nothing else from it was read. Its partial files are kept as /tmp/s0out/s0-9922.jsonl and
  s0-9923.jsonl (scratch; not evidence).
- Fixes, PR 44 e1ba3a34 (blob 85d2c841):
  - (a) each deposit's outcome is OBSERVED from out before and after: applied, clipped (at the sign bound; no band
    bound exists on c3c461e5), skipped, or mismatch. Any mismatch refuses the read. Agreement counts are reported
    per run.
  - (b) the recorded answer is the original `interact` call's own return value.
- The ONE re-run uses new output names (s0r-9922.jsonl, s0r-9923.jsonl), on the same spent tree c3c461e5 in a
  scratch worktree with only this file overlaid (_native 62bb43d4). It must reproduce identity before any field
  is read. Reading script: /mnt/project-files/g10/selection-s0-reading.py (rules of section 3; it will be updated to
  refuse on any mismatch before it is run).

**S0 item-table re-replay (dated 2026-12-06 ~22:00Z, A+B 21:49Z).** The first re-run's item table was empty on all
64 rows: the posed path calls `interact` with a feature vector, and the hook keyed items only on str stimuli. Fix PR
44 daed9ba5 (blob b3fb48b7): items keyed on the trial's item index (the stimulus by value, numbered by first
appearance in the run); red: table non-empty and every deposit on an item. The same 64 spent runs are replayed
once more on the same spent tree c3c461e5 (only this file overlaid), new output names s0r2-9922.jsonl and
s0r2-9923.jsonl. Identity and 0 mismatches must hold before any field is read; then only cause A's spread half is
read from the new table. No seed is spent. The earlier s0r rows stay as evidence.

## S1 dev read: build and run note (2026-12-06 ~22:30Z; A+B 21:49Z). Report only, cannot adopt

**Build.** PR 44 071c14ab, `instruments/g10_selection_s1.py` (blob 5cad2109), tests/test_g10_selection_s1.py, reds
first. Arms switch only the GROWN output deposit (`chat_grown_deposit`); the readout neurons' own deposit is today's
rule in every arm (disclosed: the row is about grown outputs).
- **1-0 control:** band ON, rule untouched.
- **1a error-gated:** the target's grown +1 is deposited only when the learner's own answer (interact's first
  `_argmax_label`) was wrong; today's -1 on the wrong answer stays.
- **1b global centring:** d minus the per-label CUMULATIVE mean of earlier grown deposits' d on that label
  (builder's choice, disclosed: no rate parameter; A+B may pin another).
- **Band ON in every arm:** the population's `out_band` (ratchet clip at the stack's w_max 4.0) plus
  `GrowthLoop(stop_rule="band")`; the band red checks both are set and max |grown out| <= w_max on a fixture run.
  The arm recorders (`g10_shared_weights.ArmRecorder`, N-B's recorder) now pass `band_margin` through; their
  default (False) is unchanged.
- S0's log is carried (fixed item table; the band's ratchet clip is classified as "clipped", any other unexplained
  outcome is a mismatch).

**Tree, not the spent tree.** S1 runs on the PR 44 head (the band and band stop are not on c3c461e5). The 1-0
control therefore re-runs the same (seed, id) pairs on today's tree with the band ON; every arm is read against 1-0,
never against the stored N-B rows. No seed is spent (the ids and seeds are the spent N-B ones; dev read).

**Run.** For each arm in 1-0, 1a, 1b and each seed file: `python -m snn_data_lake.instruments.g10_selection_s1 run
<rows-SEED.jsonl> ARM <out>`, outputs `g10-selection-s1/ARM-SEED.jsonl`, each once (refuses an existing file).
192 runs.

**Read (written now).** Per arm: (1) primary = runs with the lift learned (row solved) out of runs with a lift;
(2) paired against 1-0 on the same (seed, id): runs better / same / worse on solved; (3) max |grown out| (band
check, must be <= 4.0); (4) per lifting unit, its grown output to the correct label at run end; (5) any mismatch or
crash row is reported and the arm is NOT READ. Labels: "MOVES vs 1-0" only if the arm's solved count exceeds
1-0's on more pairs than it falls short; otherwise "NO MOVEMENT SHOWN (dev)". Neither label adopts anything.
**B's prediction on record (before data):** 1b stops the constant-e units learning; 1a turns them into biases that
halt the runaway.

## Cause F criteria (DRAFT r0, text only; frozen before any S1 reading)

**Question.** Is the lift "usable" only with output signs the readout cannot take (research item 0)?
**Runs.** The 42 lift runs of the S0 / N-B rows (seeds 9922, 9923; spent), at each run's FIRST lift admission
(`summary.first_lift_admission`), on the stored admission read's lift keys (`admission_reads[k].lift`). No replay,
no learner: stored keys only.
**Free read.** The stored `run_lift_real` (an exact Farkas-type witness on the lift keys, weight-free; no sign
enters). Taken as stored.
**Constrained read.** The same keys, an LP over the grown units' outputs to the answer labels with each output on
its unit's Dale side (out >= 0 for an E unit, <= 0 for an I unit) and |out| <= w_max 4.0, maximising the margin by
which the correct label's drive exceeds every other label's on all 4 items. Constrained lift = margin > 0 with the
exact check (as in the capacity family).
**Rule.** F SUPPORTED when the lift is present on the free read and absent on the constrained read in more than half
of the 42 runs. NOT SUPPORTED otherwise. Box contact on the constrained LP is reported per run; a run whose LP
returns no status is NOT READ and counts as neither.
**Red first.** A planted run whose only witness needs a negative output on an E unit reads free-present /
constrained-absent; a planted run with an all-positive witness reads present on both.
**Consequence (as section 4):** F supported -> the C1 proofs are re-read with sign-constrained outputs before any C1
claim.

**A+B folds (22:03Z), S1: CONFIRMED for its one run with these.** They govern where they differ from the run note above.
- **Pins.** PR 44 head 46094d50 (46094d5032fd563ac43c35600768bfd31a694877); `g10_selection_s1.py` blob 913e0ad2,
  `g10_selection_s0.py` blob 989cb6fa; _native 62bb43d4. Run in a detached worktree at that sha (/tmp/s1run);
  nothing merges into it mid-run.
- **Primary (denominators fixed now):** solved over ALL 64 (seed, id) pairs per arm, paired against 1-0
  (better / same / worse). Beside it: the same paired read on the 42 pairs that lifted in N-B, and the lift count
  per arm (runs whose N-B summary names lifting units). 64 is primary (the stricter).
- **Fault:** max |grown out| > 4.0 (or no band) on any row = INSTRUMENT FAULT; that arm's read is refused.
- **Disclosed:** the readout neurons' own deposit keeps today's rule in every arm.
- **1-0 vs the stored N-B rows** is reported as "band + tree effect", not judged.
- **Reds added (PR 44 46094d50):** 1a gates on the same trial's pre-deposit answer from inside interact (exactly
  one `_argmax_label` call precedes the first deposit on every taught trial; the captured answer equals
  interact's returned one; reported per row); 1b's cumulative mean is causal (excludes the current d; checked on
  the first deposit). Disclosed: 1b's early transients persist in the mean.
- **Clips counted apart:** `clipped` = the sign clip, `band_clipped` = the band's ratchet clip.
- **Pre-existing base red:** gradient_claim_gate UNDETERMINABLE=2 (present without the S1 file).

## Cause F criteria: FROZEN (r1, 2026-12-06 ~22:20Z, A+B 22:03Z folds), before any S1 output exists
r0 above governs except where these differ.
- **Free read = the same LP code** as the band_margin LP (`capacity_certificate` band read) with only the Dale and
  band bounds removed. **Identity red first:** on every one of the 42 runs, the free read's presence equals the
  stored `run_lift_real` exactly before any constrained read is taken; any disagreement stops F as an
  instrument fault.
- **One presence rule for both sides:** lift present = LP margin above floor x scale (floor 0.031, scale =
  w_max 4.0 on the constrained side and the same value on the free side, so the two sides share one bar).
- **"Absent"** needs the exact rational Farkas witness (as in the capacity family) plus the box-binding test at
  LP tolerance; an LP below the bar without that witness is NOT RESOLVED and counts toward neither side.
- **Free-absent runs** are reported separately and count toward neither side.
- **SUPPORTED** = free-present and constrained-absent on at least **22 of 42** runs. Otherwise NOT SUPPORTED.
- Planted reds as r0. Built only after this text; read once.

**Cause F, dated amendment 1 (2026-12-06 ~22:45Z, A+B 22:31Z and 22:42Z): F (a) DELETED under P8; no key-level read is run.**
A+B first picked (a), a key-level LP on the lift keys (22:31Z). Before building, the builder found its planted red
unreachable; A+B confirmed the proof (22:42Z). Recorded (A): both reviewers wrote and confirmed F (a) before this was
seen. Wording (A+B union):

"F at key level: VACUOUS by construction on the run_lift_real certificate. Argmax shift invariance removes the sign
constraint, and the scale invariance of exact (margin > 0) presence removes the |w| <= 4 cap, separately and
jointly. This is NOT shown vacuous on the real learner, where the stack cone (own label >= 0, others <= 0) and the
spiking first-crossing readout break the invariance. The open question is sign + band + cone on the real learner,
with an absolute margin floor tied to the cap (band_margin form): a (b)-form replay with grown_separator on the
pinned head, under a new pre-data line with new runs, owed only if a later read needs it."

Proof (builder's, confirmed): with weights per (label, key) and an argmax readout, adding one constant to a key's
weight for every label leaves every difference w_y - w_c, hence every margin, unchanged; so every free separator
shifts to E keys >= 0 and I keys <= 0. Silence keys add nothing (each item has one ('f', i, r) per synapse, so a
constant feature exists and a unit's silence indicator is 1 minus its fire keys). The frozen r1 F text above is
superseded by this amendment; section 4's "F supported" branch is not reached.
