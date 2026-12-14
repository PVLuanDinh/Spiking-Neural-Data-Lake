# G4 T2 positive control on the grown cascade (PC-X), design r0, 2026-12-14

Status: DRAFT r0, built beside the design under the Dec 14 fast-track ask (Luan 20:26Z: "Fasttrack development and
gets all of SNDL Engine built by 9PM tonight"). Two-lens review owed (lens A plan/method, lens B code as built).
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
- Cells: CORRECT; POS-SHUFFLED (`shuffle_positions`, witnesses and decoys together; the grown units' own placement
  is unchanged); red INCAPABLE (CORRECT positions, witnesses replaced by C16's INCAPABLE pair) must stay censored on
  every seed.
- Reading: d = U(POS-SHUFFLED) - U(CORRECT); SEPARATES iff `paired_statistic.contrast` is MET at S = 8 AND the
  INCAPABLE red holds on every seed; otherwise REFUSED (insensitive instrument). Never RED.

## 3. Placement source and kernel record

- Kernel record: `planted_record()` is the generator's own kernel (T2's control compares "the generator's own
  (correct) kernel" with its shuffled twin), Part B-shaped so `wiring_prior` reads it, marked `planted: true`, with
  the Part D fixtures' numbers (sigma 30 um, lambda 100 um, a = 1, c = 0, density 2.7e4 / mm^2) and one
  `um_per_step` = 300 um (intracortical unmyelinated conduction about 0.3 m/s at 1 ms per step; ASSUMED, not
  measured). Every planted distance is under 300 um, so every delay is 0: the delay rule is exercised but inert here
  (disclosed).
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
- The registered positive-control seeds 10410-10417 are refused without the written go (`campaign(go=True)`).

## 5. Reds and what a result means

- INCAPABLE censored on every seed: solving needs the witnesses' information, not link units over decoys.
- A SEPARATES reading licenses only: on this planted problem, with this learner, a correct kernel lets cascade
  units find clustered prerequisites faster than shuffled positions. It says nothing about H01's prior.
- A REFUSED reading leaves T2 parked; the next lever would be a selective readout (G5) or larger K.
