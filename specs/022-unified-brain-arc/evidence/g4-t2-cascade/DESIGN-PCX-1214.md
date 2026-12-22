# G4 T2 positive control on the grown cascade (PC-X), design r3, 2026-12-14

**Section 7 is the single source of truth for the cell as it now stands (r3). Sections 1-2 describe r0/r1 (K = 4,
fitted links) and are kept as history; where they differ from section 7 they are superseded.**

Status: DRAFT r3 (header history: r0 27f6f4a3, r1 75aa908e, r2 ba560901, r3 f80ac860), built beside the design under the Dec 14 fast-track ask (Luan 20:26Z: "Fasttrack development and
gets all of SNDL Engine built by 9PM tonight"). r0 (27f6f4a3) reviewed by lens A (plan/method) and lens B (code as
built), both CONFIRM WITH FOLDS; every fold is in r1 (section 6). Not frozen: section 7 is the amendment that must
be confirmed before the written go for 10410-10417.
Branch `claude/project-thread-39gwre` = PR 45 (`claude/grown-cascade-design-1205`) + PR 23 head 6cf953e4 merged in.

## 1. Why T2 is parked, and what this changes

- T2 (g4-wiring-prior.md 3.3) owes a positive control first: a planted problem whose solving feature needs
  SPECIFIC, SPATIALLY CLUSTERED earlier units; the correct kernel must beat its position-shuffled twin on U at S = 8,
  else T2 reads REFUSED (insensitive instrument), never RED.
- The W1 control (instruments/g4_part_d.py) was REFUSED on 2026-12-05: a W1 grown unit is a RELAY of its afferents,
  so the learner read the two witnesses beside every reached decoy (PC-R: 2/8 at D = 104; dilution sweep 8/6/5/0 of 8
  at D = 0/8/26/52). The bottleneck was the learner's dilution tolerance, not the kernel.
- The census (ENGINE-CENSUS-1214.md, PR 79) parked T2 on three pieces: the grown-cascade port (PR 45), a placement
  source, and a kernel record.

PC-X replaces the relay with the cascade. A grown unit READS its kernel-drawn sources through frozen links
(`GrownUnit.pre`, option A) and is ONE feature for the learner. The planted units are sources only: their output
synapses are ineligible (`out_eligible` False, never deposited), so the learner reads grown units and nothing else.
Dilution is now bounded by the number of grown units, not by the number of reached decoys.

## 2. The cell

- Learner: the canonical incumbent, stack OFF, problem B = c1d (C16's PASS problem), `ArmLearner(allowed_block =
  (10400, 10600))`, exactly as PC-R.
- Planted sheet: `g4_part_d.planted_world(record, seed)` unchanged (witness pair ids 0, 1 in a cluster at the site in
  `witness_layer()`, decoys filling a disc sheet at the record's density). A planted unit becomes a grown-code unit on
  its first draw: ids 0, 1 = C16's WITNESS pair (or INCAPABLE's pair in the red cell); id i >= 2 = the (i - 2)-th
  expressible decoy of the arm's seed (label-free skip, as `random_expressible`).
- Growth: grown units placed at the site exactly as `reach_u` places them, admitted one at a time. Each draws K = 4
  link sources without replacement from the planted and earlier grown units, p proportional to
  `wiring_prior.attach_probabilities` (W1's draw, unchanged).
- A grown unit is LINK-ONLY: every input line masked at zero, `fit_linked(..., masked=all 52 lines)` fits the link
  weights on the taught items (the port's own rule, trace_train's random-feedback form; 20 epochs, eta 0.05; start
  weight = threshold 1.0, window 12, threshold 1.0), weights projected on the source's sign, zero links dropped
  (a zero link is refused), then frozen; `check_links` passes before install. Masking is what makes the kernel
  matter: a unit with live input lines could solve from the frozen code alone (G3's D5 refutation).
- After each admission the arm is taught E = 40 epochs of its one schedule (`attempt(40)`, stop at the first stable
  solved run). U = admitted grown units at that solve; censored at budget + 1 with budget = 64 (`g4_part_d.BUDGET`).
  Total teaching at censoring = 2,560 epochs.
- Cells: PORT (the port precondition, section 6 fold A1); CORRECT; POS-SHUFFLED (`shuffle_positions`, witnesses and decoys together; the grown units' own placement
  is unchanged); red INCAPABLE (CORRECT positions, witnesses replaced by C16's INCAPABLE pair) must stay censored on
  every seed; INCAPABLE-SHUFFLED (the red under shuffled positions, report-only).
- Every row records U_reach (the first admission whose links, together with earlier ones, hold both witnesses) beside
  U, so the learning lag U - U_reach is read, not guessed.
- Reading: PORT must solve validation AND future on at least 7 of 8 seeds, else REFUSED (the instrument cannot see
  its own planted answer). Then d = U(POS-SHUFFLED) - U(CORRECT); SEPARATES iff `paired_statistic.contrast` is MET
  at S = 8 AND the INCAPABLE red holds on every seed; otherwise REFUSED (insensitive instrument). Never RED. A refused
  cell (for example a chain past the window) makes the reading REFUSED; a repeated (seed, cell) row reads INCOMPLETE.

## 3. Placement source and kernel record

- Kernel record: `planted_record()` is the generator's own kernel (T2's control compares "the generator's own
  (correct) kernel" with its shuffled twin), Part B-shaped so `wiring_prior` reads it, marked `planted: true`, with
  the Part D fixtures' numbers (sigma 30 um, lambda 100 um, a = 1, c = 0, density 2.7e4 / mm^2) and one
  `um_per_step` = 300 um (intracortical unmyelinated conduction about 0.3 m/s at 1 ms per step; ASSUMED, not
  measured). Every planted distance is under 300 um, so every delay is 0: the delay rule is exercised but inert here
  (disclosed). PC-X therefore tests NOTHING about delays or `um_per_step`: a SEPARATES is never cited for the delay
  rule (lens A fold 6).
- The planted record keeps `source: "part_b"` because `wiring_prior._check` reads only that tag; `planted: true`
  marks it. Accepted limit: a reader that checks only `source` would take it for a Part B record. Nothing outside
  this module builds one, the measured-source set stays pinned empty by a test here and in `test_grown_cascade.py`,
  and `check_wiring` refuses every unit whose placement source is not measured (lens A fold 5).
- Placement source: positions are PLANTED by the fixture. Nothing here enters `grown_cascade.
  MEASURED_PLACEMENT_SOURCES` (it stays empty; the A+B rule of 2026-12-05 23:20Z that an assumed density never counts
  as measured is untouched), and no live admission reads this module. `check_wiring` (the growth loop's gate) is not
  called: this is a fixture instrument, as `g4_part_d` is.
- What stays blocked: T2 PROPER (growth with the H01 prior vs shuffled H01) needs a MEASURED tangential kernel and
  density. G4 Part B ended REFUSED (blind instrument, 2026-12-05 22:28Z), so T2 proper cannot run on any record we
  have. A live linked admission also still needs the four silencing sites and Luan's first-live-use yes.

## 4. Seeds

- Dev look, report-only: 10584-10591 (G4 generator-development block 10500-10599, after the dilution sweep's
  10572-10579). Board check owed via the coordinator before they are called unexposed.
- The registered positive-control seeds 10410-10417, and every other registered seed 10408-10499, are refused
  without the written go (`check_seed`, at the top of `run_cell` and `campaign`). T2's confirmatory seeds
  10400-10407 are refused outright (lens B folds 1, 2).
- Decoys come from the arm's seed (C16's stream, as PC-R), not from the registered decoy block 10418-10429: a
  departure from 3.3, disclosed; the block stays unspent.

## 5. Reds and what a result means

- INCAPABLE censored on every seed: solving needs the witnesses' information, not link units over decoys.
- A SEPARATES reading licenses only: on this planted problem, with this learner, a correct kernel lets cascade
  units find clustered prerequisites faster than shuffled positions. It says nothing about H01's prior.
- A REFUSED reading leaves T2 parked; the next lever would be a selective readout (G5) or larger K.

## 6. Folds from the r0 review (lens A and lens B, 2026-12-14)

- A1 (HIGH, within-unit dilution): a grown unit starts as an OR of one witness and about three decoys, so PC-R's
  failure can come back inside the unit. Added the PORT cell (first two grown units FORCED to link one witness each
  plus K - 1 kernel draws, then kernel growth) with a 7-of-8 bar; a PORT failure reads REFUSED before any contrast.
- A2 (HIGH, learner dilution by grown count): the bound is the grown count (up to 64), and the 1205 sweep solved 0/8
  at 52 decoys. This is the PC-R failure mode under a new name, not removed. Every row now carries U_reach; the
  dev look reads the learning lag and the PORT cell against it.
- A3 (MEDIUM): section 7 below is the dated amendment that must be confirmed before 10410-10417 are read.
- A4 (MEDIUM): INCAPABLE-SHUFFLED added (report-only); the identity shuffle (d = 0 everywhere) reads REFUSED (test).
- A5, A6, A8: sections 3 and 4. A7 (geometry legitimately favours SEPARATES; grown units take over the draws from
  about t = 20 in both arms): noted, it adds to A2.
- B1, B2 (MEDIUM): seed guard as in section 4. B4: a link starts at sign x W0. B5: a chain past the window is a
  refused row, not a crash. B6: `fit_linked(masked=)` refuses lines outside the input. B7: duplicate rows read
  INCOMPLETE. B3 = the decoy departure in section 4. B8 (link weights reach about 4 x threshold; unbounded): noted,
  as the design says, the fit is the port's own rule and it carries no bound.

## 7. Amendment to freeze before the written go (draft, r5; single source of truth)

- Unit (r4, section 14): K = 2 kernel draws per grown unit, every input line masked, links start at
  w0 = threshold x exp(1 / tau) x (1 + 1e-6), threshold 1.0, window 12, and `LINK_RULE = "keep"`:
  `grown_cascade.keep_linked` keeps the excitatory draw(s) whose arrival best separates the TAUGHT labels (ties kept
  as an OR), drops the rest; the kept links are frozen. A grown unit is a relay of its best draw, read through the
  cascade port at depth 1. Rows carry `link_rule` and `k`; r1-r3 rows are never pooled with r4's.
- r5 (section 15): `LINK_RULE = "keep1"`: when draws tie at the top score, ONE is kept, picked label-blind by
  `random.Random(f"g4t2/tie:{seed}:{unit_id}").randrange` over the tied draws in source-id order (CORRECT and its
  twins share the stream). Own red: every keep1 unit holds at most one link (`keep_holds()["one_link"]`); rows
  report `tie_broken_units`. r4's every-tie path stays behind `LINK_RULE = "keep"`, unchanged.
- Pool: planted units only (`GROWN_SOURCES = False`); repeated relays of the same planted unit are allowed.
- Growth: budget 64, E = 40 epochs per admission (2,560 at censoring), stop at the first stable solved run.
- Geometry: sigma 30 um, lambda 100 um, a 1, c 0, density 9e3 per mm^2, um_per_step 300, chosen by section 11's
  rule; decoys from the arm
  seed's C16 stream; K and the record never move after any look at 10410-10417.
- Cells: PORT (unit 1 forced to relay witness 0, unit 2 witness 1, then kernel growth; bar 7 of 8 with the future
  read), PORT-D (report-only, OPEN: witness relays among the median-reach count of decoy relays), CORRECT,
  POS-SHUFFLED, INCAPABLE (red), INCAPABLE-SHUFFLED (report-only).
- Reach metric: the first admission whose KEPT links read a witness that solves on its own (section 10 fold A2;
  r4 fold A1: kept, not drawn), recorded beside U; `reach_any_drawn`, U_reach (both witnesses, kept) and
  `multi_link_units` (ties kept as an OR) recorded too.
- KEEP's claim, "a grown unit keeps an informative link through the cascade port, alone, beside kernel-drawn
  decoys", has its own red (r4 fold A3): every PORT row under KEEP keeps each forced witness ALONE (`keep_holds`;
  a PORT row with no grown unit fails it). When PORT solves at U = 1 only witness 0's forced unit exists, so the
  red then covers witness 0 only; the number of forced units checked is reported. If it fails on any seed, the
  claim is withdrawn, whatever the PORT bar says.
- Reading: PORT bar first, then `paired_statistic.contrast` on d = U(POS-SHUFFLED) - U(CORRECT) at S = 8 (paired t
  against T_BAR; a seed censored in both arms gives d = 0 and only lowers t; a zero-variance set is MET iff its
  value is > 0), and INCAPABLE censored on every seed. Fewer than 4 uncensored CORRECT seeds: the reading is
  REFUSED (uninformative), never RED.
- Licence (lens A, r3 fold A1; r4 fold A7): a SEPARATES says only "a correct kernel, plus label-supervised
  best-of-K selection on the taught items, reaches planted relays sooner than its shuffled twin, and the learner
  turns that into an earlier solve". INCAPABLE now faces selected decoys. It does NOT certify the grown-cascade
  port's combining: no fitted or graded weights, ties are an OR, never an AND; depth 1; nothing about delays or
  `um_per_step`. That piece of the port stays OPEN.
- A REFUSED row in ANY cell, report-only cells included, makes the reading REFUSED (lens B r1 fold 5).
- A source spiking at the window's last step (12) gives no relay spike inside the window: inherent, disclosed.
- Seeds: as section 4. r1, r2, r3 and r4-at-K=4 dev rows are archived, never pooled with each other or r4's.
- The 1:1 / 1:4 / 1:16 dilution series of 3.3 is replaced by U, the reach metric and the learning lag per row; the
  prior for the lag is the 1205 dilution sweep (8/6/5/0 of 8 at D = 0/8/26/52).

## 8. r2 after the dev diagnosis on 10584 (2026-12-14 ~21:10Z)

r1 on dev seed 10584 (partial, all four cells stopped at about 36 grown units, none solved): PORT never solved
although its first two units link the witnesses. Diagnosis (`cascade_latencies` on the PORT segment):
- At W0 = threshold a lone arrival never fires a unit: psp(1) = exp(-1/tau) < 1, so a link-only unit fires only
  when two sources fire together (an AND of a witness and decoys, not an OR).
- `fit_linked` (random feedback, 20 epochs) dropped the witness link to zero on one forced unit and left it under a
  decoy's (2.6 vs 10.6) on the other.
PORT variants on 10584, budget 24 (report-only): K = 4 / fit 0 solved validation at U = 4 but not the future read;
K = 2 censored with and without the fit; with the one-arrival start weight w0 = threshold / psp(1), K = 1 / fit 0
solved validation and future at U = 1, while K = 2, K = 4 and K = 4 / fit 20 censored.

r2 therefore grows K = 1 FROZEN RELAYS: one kernel-drawn source per grown unit, the link frozen at birth at w0, no
fit (`FIT_EPOCHS = 0`; the fit path stays, unused). A relay is read through the cascade port (a relay of an earlier
relay is depth 2). What this gives up, disclosed: option A's fitted link weights are not exercised, and a grown unit
combines nothing; the learner does the combining, over at most U relays. That is lens A's fold A2 in its plainest
form: dilution is bounded by U, not removed. The amendment's frozen numbers (section 7) change to K = 1, fit 0,
start weight w0; the rest stands. r3 adds: sources = planted units only.

## 9. r3 after the r2 dev cells on 10584 (2026-12-14 ~21:25Z)

r2 on 10584 (rows kept beside the dev look): PORT solved at U = 1 with the future read (10585 too); CORRECT,
POS-SHUFFLED, INCAPABLE and INCAPABLE-SHUFFLED all censored at 65. CORRECT drew NO witness in 64 grown units: grown
units are placed at the site, join the source pool, and soon take most of the kernel's mass there (lens A fold 7).
At K = 1 a relay of a relay duplicates a planted relay and adds no feature.

r3: grown relays are never drawn as sources (`GROWN_SOURCES = False`); every grown unit relays one planted unit.
Disclosed: the cascade is now exercised at depth 1 only. The amendment (section 7) adds "sources = planted units
only". If r3 still censors CORRECT on most dev seeds, the positive control reads REFUSED at this geometry and T2
stays parked. (r3 fold A3 re-words the rule: the geometry may move on dev evidence before the go, by a rule written
before any learner row at the new geometry; it never moves after any look at 10410-10417.)

## 10. Lens A on r2/r3 (2026-12-14 ~21:45Z): CONFIRM WITH FOLDS

- A1 (HIGH): r3 is PC-R at k = 1, not a cascade test. Folded into section 7's licence. The census piece "grown-cascade
  port for T2" therefore stays OPEN whatever PC-X reads: option A's fitted links lost the witness on the one seed
  tried (section 8), and no unit here combines anything.
- A2 (HIGH): PORT solved at U = 1 from witness 0 alone, so this c1d set-up does not need the conjunction. Running:
  one-witness checks on 10584-10591 (one relay, one attempt of 400 epochs, report-only): witness 0 alone solved
  validation and future on 8 of 8 seeds, witness 1 alone on 8 of 8. So on this c1d set-up either witness relay
  suffices; the reach metric is "the first relay of witness 0 OR 1" (the learner-free table already uses it), and
  section 5's conjunction wording is withdrawn: PC-X tests reaching ONE clustered prerequisite, not combining two.
- A3 (HIGH): learner-free reach (32 seeds 10500-10531, planted-only pool, K = 1, budget 64; first draw of witness 0
  or 1): CORRECT median 64 (16 censored) at the fixture 2.7e4 / 30 um, but 28-34 (5-8 censored) at (9e3, 30),
  (2.7e3, 30), (2.7e4, 10), (2.7e4, 5), (9e3, 10), (1e3, 30), (2.7e3, 60); POS-SHUFFLED 27-29 of 32 censored
  everywhere. Only rho x sigma^2 and the grown disc radius in sigma units (sqrt(64 / (pi rho sigma^2))) matter, so
  the table is flat from rho sigma^2 = 0.7 to 9.7 and jumps at the fixture's 24. The account by arithmetic is owed
  before a geometry is frozen (A's pick: 9e3 at 30 um, density only); 10500-10531 need the board check.
- A4: PORT-D added to section 7 (OPEN, not built). A5: ties rule in section 7. A6: stale text marked superseded.

## 11. Geometry rule and the fixture row (2026-12-14 ~21:50Z)

Rule, written before any learner row at a new geometry: sigma and lambda stay at the Part D fixtures (30 um,
100 um); the density is the first of (2.7e4 fixture, 9e3, 2.7e3) whose learner-free CORRECT median first hit on
10500-10531 (section 10, A3) is under half the budget (32) with POS-SHUFFLED censored on at least 3/4 of the seeds.
2.7e4 fails (median 64); 9e3 passes (median 29, 8/32 censored; shuffled 29/32 censored). Density 9e3 is frozen into
`planted_record()`; it is the ASSUMED density only (the kernel's sigma and lambda do not move), as lens A picked.

Arithmetic account (A3): with the sheet, cluster and grown disc all placed at one density, the draw depends on
rho sigma^2 (planted units per kernel area) and on the grown disc radius in sigma units, sqrt(64 / (pi rho sigma^2)).
A grown unit at radius r draws a witness with share about 2 exp(-r^2 / 2 sigma^2) / (2 pi rho sigma^2) (times the
layer factor). At the fixture (rho sigma^2 = 24) the grown disc is under one sigma, so every grown unit sits in the
same crowd of about 150 near units and the witness share is about 1 %: the median first hit is past 60. Below about
rho sigma^2 = 10 the crowd shrinks faster than the grown disc spreads, and the median settles near 30. Exact
constants are not claimed.

Fixture row (r3, 2.7e4, seed 10584 only, report-only): PORT solved at U = 1 (future read too); CORRECT censored
(first witness relay at unit 62); POS-SHUFFLED censored (no witness drawn); INCAPABLE censored; INCAPABLE-SHUFFLED
censored. The run was stopped after 10584 to re-run the dev look at 9e3 (rows archived, never pooled).

## 12. Lens B on the r1-r3 code (2026-12-14 ~22:00Z): CONFIRM WITH FOLDS

Folded: the MIN_LIVE = 4 rule implemented with a red; `reach_any` recorded per row (rows written before this fold
lack the field and derive it from `witness_draws`, same value); the PORT test asserts a real forced witness
relay; the zero-d test renamed; `grow_unit`'s docstring; the witness ids asserted at 0 and 1; section 7 states that
a refused report-only row refuses the reading. Verified by B: w0 fires one arrival at the next step; PORT's empty
draw consumes no RNG; the frozen path still runs check_links; the planted-only pool.

## 13. Dev look r3 at 9e3, seeds 10584-10591 (report-only, 2026-12-14 21:50Z-23:40Z): REFUSED (uninformative)

Rows: `dev/r3-9e3-dev-rows.jsonl` (39 of 40 cells at writing; 10591 INCAPABLE-SHUFFLED was still running and is
report-only). Head of the instrument: 069741b1 (the rows' `reach_any` is derived from `witness_draws` for rows
written before that fold).

| cell | solved (of 8) | notes |
|---|---|---|
| PORT | 8 (U = 1, future read too) | the port precondition passes: a witness relay alone solves |
| CORRECT | 2 (U = 4, 14) | a witness relay was drawn on 7 of 8 seeds (first at 3, 44, -, 12, 28, 33, 7, 35) |
| POS-SHUFFLED | 0 | a witness relay was drawn on 1 of 8 (10591, at 35) |
| INCAPABLE | 0 | red holds |
| INCAPABLE-SHUFFLED | 0 of 7 in | report-only |

Reading under section 7: PORT passes (8/8), then only 2 of 8 CORRECT seeds are uncensored (< MIN_LIVE 4), so the
positive control reads **REFUSED (uninformative)**, never RED. T2 stays parked; nothing is deleted.

What it shows:
- The KERNEL separates: the correct kernel reaches a clustered witness on 7 of 8 seeds within 64 units, the shuffled
  twin on 1 of 8 (learner-free reach on 10500-10531 agreed).
- The LEARNER does not turn reach into a solve. With the witness relay first (PORT) it solves at U = 1; with 2 to
  43 decoy relays installed before it (CORRECT), it solved on 2 of 7, both early (3 and 7). This is the 12-05 PC-R
  dilution floor again (lens A fold A2), now measured on relays the kernel chose.
- So the instrument's insensitivity sits in the readout, not in the wiring. The levers are outside this row: a
  selective readout (G5; the 12-05 O1/O2 work), or a grown unit that COMBINES its sources so that one unit carries
  the witness without the crowd. The latter needs a link-fit rule that keeps a witness link (section 8:
  `fit_linked`'s random-feedback form lost it), which is the open part of the grown-cascade port.
- 10500-10531 (reach check) and 10584-10591 are now exposed; the confirmatory 10410-10417 are untouched.

## 14. r4: a link rule that keeps the witness link (KEEP), 2026-12-14 ~23:50Z

(Where this section's first text differs from section 7 or 14.1 -- "at least one link always survives", "K = 4",
"the code default stays r3" -- those are superseded: inhibitory draws are always dropped, K = 2, defaults are r4.)

Asked for (coordinator, 23:36Z): the open part of the grown-cascade port, a link-fit rule that keeps a witness link.

Why `fit_linked` lost it (section 8): its update is trace_train's random-feedback rule, one scalar error
L = sum_c b_c (y_c - p_c) with a FIXED RANDOM b. Every link moves by the same L times its own eligibility, so the
link that arrives most often and earliest grows most, whatever it carries. On 10584 the decoys fire on half the
items at random times; the witness fires only on its labels. The random b never asks the unit to carry the
witness's label, so nothing protects the witness link.

KEEP (`grown_cascade.keep_linked`, taught data only, no held or future item read): a link ARRIVES on an item when
its source fires and t + delay < window. Its score = max over labels c of |P(arrive | y = c) - P(arrive | y != c)|.
Every link tied at the top score keeps its start weight w0 (one arrival fires the unit); the rest drop to zero and
are removed. At least one link always survives. A unit with two equally informative sources is their OR.

Measured before the rule was written (`/tmp` scratch, seeds 10584, 10585, 10590 WITNESS and 10584 INCAPABLE, 202
planted sources, 32 taught items, 9 labels): each witness scores 0.5, the best decoy 0.25, the median decoy 0.0;
with the INCAPABLE pair in their place, they score 0.0 and the best units are decoys at 0.25. So under KEEP a grown
unit whose K draws hold a witness keeps the witness alone, and an INCAPABLE unit keeps a decoy.

r4 numbers (draft, pre-go, on dev seeds only): K = 4 kernel draws per unit (r1's K = 4 failed because W0 =
threshold made a unit an AND; at w0 with KEEP it is a relay of its best draw), LINK_RULE = "keep". GROWN_SOURCES
stays False, geometry stays 9e3 (section 11). The code default stays r3 (K = 1, frozen) until the r4 dev look and
both lenses confirm; then section 7's frozen numbers move to r4.

What KEEP is and is not, disclosed:
- It is a SELECTION rule over the kernel's draws, not a gradient fit. It uses the taught labels, as fit_linked does.
  The kernel still decides what a unit can reach; KEEP only chooses among the K it drew. POS-SHUFFLED and the
  INCAPABLE cells run the same rule.
- It certifies that a grown unit keeps an informative link through the cascade port. It does not certify a
  weighted combination of several sources (an AND, or graded weights): ties give an OR, nothing more. That piece of
  the port stays open and is named, not hidden.
- More draws per unit (K = 4) reach a witness sooner in BOTH CORRECT and POS-SHUFFLED; the contrast is still the
  kernel's (section 13: 7/8 vs 1/8 seeds reached at K = 1).

### 14.1 Folds from lens A and lens B on r4 (2026-12-14 ~23:55Z; both CONFIRM WITH FOLDS, all folded)

Lens B (code): (1, high) an inhibitory link was scored as if its arrival fired the unit: KEEP now scores only
excitatory links and always drops inhibitory ones (all zeros if none is excitatory; the planted sources here are
all excitatory, so this is a guard, red test added); (2) an empty link list raises a named error; (3) grow_unit
raises on an unknown rule itself, not only via run_cell; (4) the fit path now needs `LINK_RULE = "fit"` as well as
FIT_EPOCHS > 0 (said in the constant's comment); (5) the docstring cites this section instead of quoting numbers.
Lens B checked the arrival bound: at w0 one arrival at step a fires the unit at a + 1, so it fires inside the
window iff a < window, KEEP's test; the r3 path is byte-identical by default.

Lens A (design): no leak found (KEEP reads only `trace_items`, the 32 taught items; held and future never), the
INCAPABLE red stays reachable (harder, it now faces best-of-K decoys), PORT is not vacuous (a forced witness competes
with K - 1 kernel decoys). Folds: (1, high) reach is now counted from KEPT links (`reach_any`, U_reach), the drawn
count kept as `reach_any_drawn`; (2, high) rows carry `link_rule`; (3, high, P8) KEEP's claim got its own red,
`keep_holds` (section 7); (4) K re-checked learner-free under section 11's rule, below; (5) ties: rows report
`multi_link_units`; the witness-plus-decoy OR needs a decoy at the witness's score, which no dev seed shows (6);
witnesses 0 and 1 drawn together give an OR of both (CORRECT only, disclosed); an all-zero tie keeps every draw;
(6) per-seed margins, below; (7) section 7 rewritten to r4; (8) r4 was designed after the r3 dev look on
10584-10591, so the r4 dev look on the same seeds is NOT fresh evidence (disclosed; unexposed dev seeds were not
used because the seed board was not checked in this thread); (9) KEEP refuses a target that is not one-hot.

Margins (fold 6, `dev/keep_margin.py`, `dev/r4-keep-margins.txt`): on every dev seed 10584-10591, witnesses 0
and 1 score 0.5 on the taught items and the best of planted decoys 2-201 scores 0.25 (the sheet holds 1,000; the
rest were not scored). So a unit that draws a witness keeps it alone.

K by section 11's rule (fold 4, learner-free, `dev/reach_check_k.py`, seeds 10500-10531, density 9e3): CORRECT
median first draw of a witness / POS-SHUFFLED censored of 32: K = 1: 29 / 29; K = 2: 15.5 / 25; K = 3: 9.5 / 23;
K = 4: 7 / 21. The rule (CORRECT median under 32 AND POS-SHUFFLED censored on at least 24 of 32) passes at K = 1
and 2 and fails at 3 and 4. r4 takes K = 2 because it is the ONLY K that passes the rule and lets KEEP choose at
all: at K = 1 KEEP has one draw, so r4 would be r3 exactly (already REFUSED). Disclosed (re-check fold 1): the
K = 1 and K = 4 lines were run first, the K = 2 and K = 3 lines next, and K = 2 was chosen after all four were
seen; the K = 4 learner partials below (10584-10587) had also been seen; no learner row at K = 2 had been read.
The pass at K = 2 is thin: POS-SHUFFLED censored on 25 of 32 against a bar of 24, so one seed decides it. All of
this is on dev seeds; 10410-10417 are untouched. With
the margins above, drawn reach equals kept reach here. The r4-at-K=4 learner cells started earlier (10584 CORRECT
solved at U = 1, PORT at U = 1; 10585, 10586, 10587 CORRECT unsolved at 24-28, 10587 kept both witnesses by 16;
10584 POS-SHUFFLED unsolved at 27) were stopped and are not pooled.

### 14.2 Re-check of the r4 folds (one reviewer as lenses A + B, 2026-12-15 ~00:05Z): CONFIRMED WITH FOLDS

All fourteen folds verified. Remaining, folded: (1) K = 2 argued as the only K that passes and lets KEEP choose,
order of the K lines and the seen K = 4 partials disclosed, thin 25/24 pass disclosed (14.1); (2) `keep_holds`
returns the forced units checked and fails a KEEP PORT row with no unit (red test); section 7 says the red covers
witness 0 only when PORT solves at U = 1; (3) a REFUSED row appends None to `witness_kept` so the lists stay in
step; (4) stale section 14 text marked superseded, the KEEP claim named in section 7, r4-at-K=4 rows never pooled.

## 14.3 Dev look r4 (K = 2, KEEP, 9e3), seeds 10584-10591, report-only (2026-12-15 01:03Z-03:00Z): REFUSED (uninformative)

Rows: `dev/r4-k2-keep-dev-rows.jsonl` (40 of 40; instrument head b9d7fe6d code, run via `dev/run_one_cell_r4.py`;
a first start was cut by a cloud restart, its one row is archived, never pooled). `reading()` on the rows:
`{'keep_holds': {'holds': True, 'units': 8}, 'port_solved': 8, 'reading': REFUSED, 'why': 'uninformative: 1/8 CORRECT'}`.

| cell | solved (of 8) | kept-witness reach (first unit) | units with an OR of 2 (of 64) |
|---|---|---|---|
| PORT | 8 (U = 1, future read too) | 1 on every seed | 0 |
| CORRECT | 1 (10589, U = 37) | 7 of 8 (6, 7, 10, 14, 17, 18, 21) | 24-39 |
| POS-SHUFFLED | 0 | 1 of 8 (10591, 18) | 32-43 |
| INCAPABLE | 0 | (INCAPABLE pair kept on 6 of 8: they tie with decoys at 0) | 33-42 |
| INCAPABLE-SHUFFLED | 0 | report-only | 33-43 |

What it shows:
- KEEP does its job: `keep_holds` holds (each forced witness kept ALONE, 8 forced units; PORT solves at U = 1 so
  witness 1's unit is never grown) and the kept-witness reach separates as the kernel's does (7/8 vs 1/8).
- The learner still does not turn reach into a solve: CORRECT kept a witness by unit 6-21 on 7 seeds and solved
  on 1. Worse than r3 (2/8), and the rows say why: KEEP keeps every tie, and most draws tie (two decoys both at
  0 or both at 0.25), so about 35 of 64 units are an OR of two decoys -- each a noisier feature than r3's relay.
  Lens A fold 5 predicted this within-unit dilution; it is measured here.
- So the readout's dilution floor (section 13) is still what blocks T2's positive control, and KEEP's ties add to
  it. Two levers stay outside this row: a label-free tie-break (keep one draw, e.g. the lowest id -- a one-line
  change to KEEP, but not re-run here: no retuning after a look without a new written rule), and a selective
  readout (G5). The port's weighted / AND combining stays OPEN. T2 stays parked; nothing is deleted.
- 10584-10591 are now exposed at r4 too; 10410-10417 are untouched.

## 15. r5 (draft, written BEFORE any r5 row): a label-blind tie-break for KEEP (2026-12-15 ~02:40Z)

Why: section 14.3 measured about 35 of 64 KEEP units as an OR of two decoys, because KEEP keeps every draw tied at
the top score and most decoy draws tie (both 0 or both 0.25). Coordinator (02:33Z): build lever 1, a label-blind
tie-break, on the two lenses' joint recommendation; lever 2 (selective readout) belongs to G5's E.S1 posed-reader
work in thread "Redesign how posed problems read the reservoir" and is not built here.

Rule (r5): KEEP scores as r4. If more than one excitatory draw ties at the top score, keep exactly ONE of them,
chosen without reading any label, arrival or score beyond the tie itself. Options put to the lenses:
- (a) seeded random: a draw from `random.Random(crc32(b"g4t2/tie") ^ seed ^ unit_id)` among the tied ids, in id
  order;
- (b) nearest source (smallest `distance_um`, then lowest id): kernel-consistent, but it gives geometry a second
  say inside the unit (CORRECT and the shuffled twin run it alike);
- (c) lowest source id: simplest, but ids 0 and 1 are the witness (or INCAPABLE) pair in every cell, so it would
  favour them in any tie: rejected by the author for that reason.
Author's recommendation: (a). Everything else in section 7 stays (K = 2, 9e3, planted sources only, KEEP red);
`multi_link_units` must then read 0 on every row (a new red for the rule itself).

Run plan, fixed now: one dev look, all five cells on 10584-10591, report-only; r4 rows are never pooled with r5's;
whatever r5 reads, nothing about K, geometry or the tie rule moves on its result without a new written rule; it
never touches 10410-10417.

### 15.1 Joint recommendation (lens A + lens B, 2026-12-15 ~02:50Z): (a) seeded random, CONFIRM WITH FOLDS

Both lenses independently recommend (a). (b) gives geometry, the very thing CORRECT and POS-SHUFFLED differ in, a
second cell-unequal say inside the unit; (c) hands INCAPABLE units their uninformative pair (it ties decoys at 0)
and keys picks to the witness id convention. Folds taken:
- Seed per unit from a STRING, `random.Random(f"g4t2/tie:{seed}:{unit_id}")` (sha512, same on every platform):
  `crc32 ^ seed ^ uid` collides across dev seeds (10584 ^ 3 == 10587 ^ 0), lens B checked. A fresh Random per
  unit, never a shared stream that would move on the label-derived tie history (lens A). The cell is left out of
  the seed on purpose: paired cells get the same picks. The arm's numpy draw stream is not touched, so r5's
  `witness_draws` must equal r4's unit for unit (checked after the run, reported, never pooled).
- `keep_linked(..., tie_seed=None)`: None = r4 (every tie kept, tests renamed `r4_keeps_every_tie`); a seed keeps
  one, sorted by source id inside the function (order-independent, red test); `keep_scores` split out so rows
  can report `tie_broken_units` (if it reads 0 the rule never acted).
- Red: every keep1 unit has AT MOST one link (an all-inhibitory draw keeps none; none here: planted signs are +1).
- Disclosed: in CORRECT a unit drawing both witnesses now keeps one of them (r4 kept their OR); in PORT a decoy
  tied with the forced witness at 0.5 would drop the witness half the time and fail `keep_holds` -- the claim
  failing, not a bug.

### 15.2 Stop rule, written before any r5 row (lens A fold 5)

This is the third look at 10584-10591. If the r5 dev look reads, under section 7: PORT >= 7 of 8, keep_holds and
one_link hold, CORRECT uncensored on >= 4 seeds, the contrast MET and INCAPABLE censored on every seed, the r5
amendment is put forward for the written go on 10410-10417 (nothing moves). Otherwise the in-unit lever is used
up: there is no r6 on these seeds, T2 stays parked, and the positive control waits on a selective readout,
which is G5's E.S1 posed-reader work (thread "Redesign how posed problems read the reservoir"), not built here.

### 15.3 Dev look r5 (K = 2, keep1, 9e3), 10584-10591, report-only (2026-12-15 02:37Z-04:25Z): REFUSED (uninformative)

Rows: `dev/r5-keep1-dev-rows.jsonl` (40 of 40, head 0af8f2363). `reading()`: `{'keep_holds': {'holds': True,
'units': 8, 'one_link': True}, 'port_solved': 8, 'reading': REFUSED, 'why': 'uninformative: 2/8 CORRECT'}`.
r5's `witness_draws` equal r4's on every row's shared prefix (only the tie rule moved).

| cell | solved (of 8) | kept-witness reach | tie_broken_units (of 64) |
|---|---|---|---|
| PORT | 8 (U = 1) | 1 on every seed | 0 |
| CORRECT | 2 (10585 U = 18, 10587 U = 6) | 7 of 8 (6-21) | 33-41 on censored seeds |
| POS-SHUFFLED | 0 | 1 of 8 | 32-43 |
| INCAPABLE | 0 | red holds | 33-42 |
| INCAPABLE-SHUFFLED | 0 | report-only | 33-43 |

The tie-break acted (one link per unit everywhere; 32-43 tied units per censored row) and the red rules hold, but
CORRECT solves on 2 of 8, the same as r3's frozen relays. So within-unit ties were not what blocked the solve; the
readout's dilution floor is. Under the stop rule (15.2) the in-unit lever is used up: no r6 on these seeds, T2
stays parked, and the positive control waits on a selective readout (G5's E.S1 posed-reader work, thread
"Redesign how posed problems read the reservoir"). Nothing is deleted; 10410-10417 are untouched.
