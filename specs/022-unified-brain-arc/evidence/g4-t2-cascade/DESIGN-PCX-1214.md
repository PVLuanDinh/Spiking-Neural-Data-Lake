# G4 T2 positive control on the grown cascade (PC-X), design r3, 2026-12-14

Status: DRAFT r1, built beside the design under the Dec 14 fast-track ask (Luan 20:26Z: "Fasttrack development and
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

## 7. Amendment to freeze before the written go (draft)

Frozen numbers for a reading on 10410-10417 (r2): K = 1, budget 64, E = 40 epochs per admission (2,560 at
censoring), no fit, links frozen at w0 = threshold / psp(1) (threshold 1.0), window 12, every input line masked, planted record
sigma 30 um / lambda 100 um / a 1 / c 0 / density 2.7e4 per mm^2 / um_per_step 300, decoys from the arm seed's
C16 stream, cells PORT / CORRECT / POS-SHUFFLED / INCAPABLE / INCAPABLE-SHUFFLED, PORT bar 7 of 8, contrast at
S = 8. The 1:1 / 1:4 / 1:16 dilution series of 3.3 is replaced by U_reach and the learning lag per row (the
series located the readout floor for relays; link units change what dilutes). These numbers move only by a dated
change before the go, never after a look at 10410-10417.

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
stays parked; retuning the planted sigma or density after a look is not allowed under the same seeds.
