# G4 / T112 -- the anatomical wiring prior: the H01 distance kernel first (G7's T3), then the attachment rule (pre-registration, P0 freeze text)

Plan row: PLAN-FINAL G workstream, G4 / T112 (its bullets and the 2026-09-25 dated note), G7's deciding tests T2, T3 and
T4's wiring half (`evidence/g7-organizing-unit.md` sections 3, 5, 6), Part F's G-R4, and H-R1 (the T063 negative, cited,
never reused). Owner rules binding here: POLICIES P2, P3 (+ amendment), P4d (decision C: "wiring follows rules (layer
target x distance kernel x shared-partner bonus) ... anatomical data is a fitted prior that must beat a shuffled copy"),
P8 and the cross-cutting invariants. The owner's work loop (2026-10-03) puts T3 first.

**Status: P0 FREEZE TEXT (2026-10-03), lead read + advisor + Codex critique folded; the lead commits it.** Section 2.14 governs 2.2-2.13, 3.1b, 3.5 and section 5 where they disagree. Section 2
(T3) is written to be frozen as is; sections 3.1-3.5 (Parts B-E) are outlines, each owing its own dated pre-registration
amendment before its first run. Every number marked (projection) is unmeasured; every other number was measured on the
date given, at `e1b3ae3c`, in the worktree `claude/g4`.

## 1. Territory (measured 2026-10-03 at `e1b3ae3c`)

1. **The plan's test.** T3 (g7 section 6): connection probability against distance on H01 -- Gaussian, exponential,
   both, or flat -- scored on held-out neurons, after a planted Gaussian (sigma = 100 um) is recovered within 10%, else
   REFUSED as a blind fit; red: the Gaussian loses to the exponential or the flat model. G-R4's first clause adds: "the
   fitted spatial model fails held-out neurons or regions". G4's first bullet: fitted "by ELIGIBLE pair counts over
   distance"; a global width (the baseline) against partially pooled pathway widths and a distance-free model.
2. **The data.** `data/h01/h01_c3_graph.npz` (gitignored; sha256 `a1d0491a...0549`, equal to
   `tools/h01_c3_graph_pin.json` stage `166-shards...#2`, re-hashed today): 14,215 units, all signed (9,793 excitatory,
   4,422 inhibitory -- the CELL's Dale sign from cell type; T062 recorded that the export's per-synapse type agrees with
   it on only 0.3014 of 202,232 synapses and retired that gate as an instrument defect, replacing it by (e'), r 0.4527);
   70,001 directed aggregated pairs (`pre_idx`, `post_idx`; `n_syn` 1-72, 104,959 synapses); `xyz_nm` int64. Units per
   band: L1 527, L2 4,709, L3 2,946, L4 2,509, L5 2,015, L6 1,040, white matter 469. The node set is NOT selected on the
   outcome: T062 recorded 2,988 units with no in-edge and 3,609 with no out-edge (read from the T062 record, not
   recomputed here). Edge density 70,001 / (14,215 x 14,214) = 3.46e-4.
3. **The geometry.** Extents 3,172.0 x 1,949.9 x 167.6 um (x, y, z; largest pair distance 3,727 um): a slab whose third
   axis is thinner than one Gaussian of sigma 100 um is wide at 2 sigma. The radial (pia -> white matter) axis lies in the
   x-y plane (`placement.layer_of(x, y)`, H01's `fix_layer_mem` circle rule), not along z. T062's unit gate (c) holds the
   frame (declared 8 x 8 x 33 nm, ratios 0.860 / 0.852 / 1.017).
4. **Incumbents (P2).** No module fits or applies a distance-dependent connection kernel. Searched: a regex over `src/`
   for distance kernels / `exp(-d` / connection-probability names (it FIRES on `growth/arealization.py::
   OrganizerField.sample`, `np.exp(-d / self.lam)` -- a 1-D positional-information field, a different job), `graphify
   query` over the main graph (nearest nodes: `basic_components.Connection`, `prior_drift_harness`; neither is a spatial
   kernel), and `SRC_INVENTORY.md`. Adopted, never re-derived: `growth/h01_ingest.py` (the artifact, its pin and gates;
   `DATA_DIR = REPO / "data" / "h01"`, absent in this worktree), `growth/placement.py` (`layer_of`, `LAYER_NAMES`,
   `assign_sign`, `place`, `place_grown`, `region_prior`), `reservoir/cortical_microcircuit.py::CONN_PROB` (driverless;
   Part C makes placement its first reader), `instruments/paired_contrast.py` (`contrast`, `permutation_fpr`, the seed-
   paired t at `T_BAR = 1.895`). Distinct, recorded: `sleep/structural_rewiring.py` forms synapses uniformly (no kernel);
   `growth/ng_snn.py::NGSNN` grows dense input rows with no position.
5. **Exposure.** No committed record fits connection probability against distance on H01: a grep for
   distance/sigma/gaussian/exponential over the T062, T063 and S1 evidence, specs/011, `h01_ingest.py`, `placement.py` and
   `prior_drift_harness.py` finds only T063's PSI "distance" and a random projection (the grep's positive control: it
   fires on those). This draft's pilot read POSITIONS only (item 6); the H01 edges' relation to distance is unread.
6. **Design pilot (out of tree: `scratchpad/g4/g4_t3_pilot.py`; development seeds 10000-10003, spent; outcome-blind).**
   Synthetic edges planted on H01's own 14,215 soma positions at H01's edge count, K = 5 neuron folds, the four models
   below, held-out log-likelihood (LL) on every pair touching the held-out fold, summed over folds:

   | seed | planted truth | edges | width fitted on all pairs | held-out LL vs flat (nats): G / E / both | best |
   |---|---|---|---|---|---|
   | 10000 | Gaussian, sigma 100 | 70,174 | sigma 100.15 (folds 99.96-100.34) | +384,828 / +378,438 / +384,828 | G |
   | 10001 | exponential, lambda 100 | 70,216 | lambda 100.16 (folds 99.70-100.45) | +268,189 / +277,303 / +277,299 | E |
   | 10002 | flat | 69,743 | sigma 4.4e8 (degenerate) | -0.0 / -0.1 / -2.0 | flat |
   | 10003 | G 100 + 0.2 x E 300 | 70,044 | -- | +136,272 / +165,459 / +177,836 | both |

   No probe built a Brain or touched the lake home (PROTOCOL 4b; `~/.snn_data_lake` mtime 2026-09-24, unchanged).
   Cost of one unit (one seed, K = 5): pair histogram 6.7-7.9 s (2.02e8 ordered pairs, numpy, one process), planted draw
   8.1-11.8 s, all 20 fits 0.2-0.4 s. **Incident kept as a constructed red:** the first run read sigma 9,122 um and "both"
   +2,991 nats on the planted Gaussian -- a bin-layout bug (counts laid out fold-major, reshaped bin-major) scrambled every
   bin. Nothing in the fit refused it; only the planted recovery did. Check 2.11 (c) makes that the REFUSED red.
   Two facts the pilot surfaced that bind the design: (i) flat is NESTED in the Gaussian (sigma -> infinity) and the
   pilot's planted-flat Gaussian sat 0.0 nats from flat, so "the Gaussian LOSES to flat" cannot fire (section 2.7);
   (ii) in the planted mixture the exponential beats the Gaussian and the mixture beats both (section 2.8).
7. **Seed block.** 10000-10999 (SEEDS.md). A seed-context regex (`Random(` / `seed` / `default_rng(` / `manual_seed(`
   within 30 non-digits of the number) fires on the known seed 4242 (22 hits in 14 files) and finds in this block only
   two DERIVED-stream constants, `faculties/synfire_chain.py` (`Random(self.seed + 10007)`) and
   `instruments/ignition_instrument.py` (`seed * 10007 + ...`); neither is a recorded seed set. Reported to "main";
   10007 is excluded from every allocation below.

## 2. Pre-registration: T3 -- does H01 favour a Gaussian distance kernel?

### 2.1 Question, and what a result licenses

- **Question.** On H01's c3 graph as released, is the probability that an eligible ordered pair is connected better
  described, on held-out neurons and held-out regions, by a Gaussian of soma distance than by an exponential or a
  distance-free (flat) model?
- **A PASS licenses only** "on this graph, the Gaussian is not refused by the exponential or the flat model at soma-
  distance grain", and, if its contrast is met, "the graph favours the Gaussian over the exponential". It is a property
  of ONE dataset: one human, one ~1 mm^3 temporal-cortex fragment, an automated reconstruction whose observed density
  (3.5e-4) is two orders below biological short-range connection probability. FR-007 binds: H01 "is a measurement of a
  HUMAN brain that a microscope saw, NOT a measurement of this brain -- any quantity derived from it is a prior". A PASS
  never licenses a benefit to the engine (that is T2 and Part D), a biological law, or the attachment rule's charge.
- **Not separable by any control here (disclosed, not handled):** the observed kernel is anatomy times reconstruction
  completeness. Synapses on axon fragments not agglomerated to their soma are lost, and that loss grows with path
  length from the soma; slab truncation at the z faces loses paths that leave the 168 um volume. The planted stage proves
  the FITTER is not blind; it cannot prove the DATA's kernel is anatomical. The z-interior reading (2.4) bounds the
  truncation half only.

### 2.2 Data, eligible pairs, distance (frozen)

- Source: the artifact at a path passed in (the instrument never resolves `h01_ingest.DATA_DIR` silently); refused
  unless its sha256 equals the pin's `artifact_sha256` and `n_nodes == 14215`, `n_edges == 70001`. The campaign reads
  THIS worktree's gitignored `data/h01/h01_c3_graph.npz` (copied by the orchestrator 2026-10-03, sha256 re-verified
  `a1d0491a...0549`), never the main checkout's `data/` (main's ruling on Q5). The pilot (1.6) read the main checkout's
  copy read-only, positions only, before that ruling; disclosed.
- Eligible pairs: every ORDERED pair (i, j), i != j, of the 14,215 units (202,052,010 pairs). Connected: (i, j) is one of
  the 70,001 (`pre_idx`, `post_idx`) rows, whatever its `n_syn`. Self-pairs excluded; reciprocal pairs count twice (once
  per direction). No unit is filtered by degree, layer or sign in T3.
- Distance: 3-D Euclidean soma-to-soma, `xyz_nm / 1000` in um, float64. Binned at 1 um (3,729 bins; the last bin closes
  at the largest distance); a bin is scored at its centre. (The pilot's recovery error at 1 um bins was 0.15%.)

### 2.3 Models and the fit (frozen)

- flat p(d) = p0; Gaussian p0 exp(-d^2 / 2 sigma^2); exponential p0 exp(-d / lambda); both (mixture) a exp(-d^2 / 2
  sigma^2) + c exp(-d / lambda), a, c >= 0. All parameters fitted on the log scale.
- Fit: maximum binomial likelihood over the training bins, sum_b k_b log p(d_b) + (n_b - k_b) log(1 - p(d_b)), with p
  clipped to [1e-300, 1 - 1e-15]. Start: a 40-point log grid of the width over [10, 3162] um with the amplitude profiled
  under the Poisson approximation; then Nelder-Mead (xatol = fatol = 1e-6, 4,000 iterations). The mixture starts from the
  fitted Gaussian and exponential. Flat is closed-form (k / n). A width above the largest pair distance is DEGENERATE: the
  record names it, and the model is scored as fitted.

### 2.4 Held-out scoring (frozen)

- **Neuron folds (the primary).** Per partition seed s, `np.random.default_rng(s).permutation(14215) % 5` assigns units to
  K = 5 folds. For fold f: train = pairs with BOTH units outside f; test = every pair touching f. Each model is fitted on
  train and scored on test; per seed the score is the sum over the 5 folds. The SAME partition serves every model
  (the pairing).
- **Region blocks (G-R4's "held-out regions"; the second instrument).** Four blocks by the x quartiles of soma position
  (tangential to the radial x-y circles; every block spans every layer): train = pairs with both units outside block r;
  test = pairs touching block r. Deterministic (no seed); four per-block readings.
- **z-interior robustness reading.** The same neuron-fold scoring restricted to units whose z lies in the central half of
  the slab's z extent ([z_min + 41.9, z_max - 41.9] um, a quarter of the thickness trimmed from each face -- a disclosed
  session choice). It exists so that a ranking produced by truncation at the faces cannot be read as anatomy.

### 2.5 Statistic, bar and inference (frozen)

- Per seed s, a contrast's value is d_s = LL_held(A) - LL_held(B) in nats (summed over folds). Decision by
  `paired_contrast.contrast(name, diffs, T_BAR)` on exactly 8 values, one-sided, `T_BAR = 1.895` (Part F's rule at S = 8);
  the exact sign-flip false-positive rate (`permutation_fpr`, 2^8 masks) is printed beside it. A contrast is MET only if
  it is non-degenerate, its t exceeds T_BAR, AND its mean exceeds the null band B (below); a degenerate row reads NOT MET.
- **The null band B (derived, not picked; P1 case (a)).** Measured in the planted stage BEFORE H01's edges are read: for
  each contrast and each scoring (neuron folds; each region block; z-interior), B = the largest |d| that contrast takes
  over the 8 planted-flat seeds under that same scoring, where every model reduces to flat. (Pilot, neuron folds: about
  0.1 nats for E - G, 0.0 for G - flat, 2.0 for both - G.) Every planted row of 2.6 is scored through all three
  scorings, so the region blocks and the z-interior reading carry their own positive controls.
- **What carries the inference, disclosed.** The 8 partition seeds re-partition ONE fixed dataset: they share almost every
  pair, so the t measures stability across partitions, not sampling uncertainty, and any systematic difference reaches
  an enormous t. The project rule is kept as the decision; the region blocks are the second instrument that must AGREE
  (2.7); effect size is reported in nats per held-out edge-instance with the planted-truth discrimination beside it for
  scale (pilot: about 0.05 nats per edge for G vs E at the planted Gaussian, 0.07 at the planted exponential). A met
  contrast whose mean is below one tenth of the matching planted discrimination reads "met, resolution-flagged" (a flag
  routed to the owner, never a change of verdict; the precedent is G1(c)'s skew flag). The population uncertainty (one
  specimen) is not measured by anything here and nothing claims it.

### 2.6 The planted stage (the precondition; G-R4's REFUSED clause, strengthened)

Run FIRST, on H01's real positions, at H01's edge count (p0 set so the expected edge count is 70,001), each truth on its
own 8 seeds, every reading through the SAME code path H01 will take. All must hold before H01's edges are read:

| planted truth (seeds) | must read | role |
|---|---|---|
| Gaussian sigma 100 um (10120-10127) | sigma fitted on all pairs within [90, 110] um on EVERY seed; G - E and G - flat MET | the plan's REFUSED clause (strengthened: the selection, not only the width) |
| exponential lambda 100 um (10130-10137) | E - G MET | the red "Gaussian loses to the exponential" is reachable; an E-win on H01 is believable |
| flat (10140-10147) | G - flat NOT MET; reading RED-flat | the false-positive control (slab geometry and folds manufacture no distance dependence) and the reachable form of the flat red; defines B |
| mixture G 100 + 0.2 x E 300 (10150-10157) | both - G and both - E MET | the mixture reading is sighted |
| Gaussian and exponential at 50, 200, 400 um (G50 10160-10167, G200 10170-10177, E50 10180-10187, E200 10190-10197, G400 10200-10207, E400 10210-10217) | the matching single kernel MET over the other | the selection is not tuned to one scale (strengthening) |
| Gaussian and exponential 100 um, degree-corrected: p_ij proportional to out_i x in_j x g(d) with H01's own out- and in-degree sequences (10220-10227 G, 10230-10237 E) | the matching kernel MET | realistic heterogeneity does not flip the selection (strengthening; reads degree MARGINALS only, which T063 already exposed) |
| z-interior subset: Gaussian, exponential, flat at 100 um (10240-10247, 10250-10257, 10260-10267) | as the rows above | the robustness reading has its own positive control |

Any row failing -> **REFUSED (blind fit)**: the H01 reading is not taken, nothing is deleted, the fitter is repaired and
the stage re-run on the reserve seeds (10270-10299) under a dated amendment. (Seeds, validation set and reserve mapping superseded by 2.14 A5-A6.)

### 2.7 The reading (G-R4's T3 clause and first clause; a pure function, rows read top to bottom, first that applies) -- table and flat paragraph superseded by 2.14 A1-A3 (heading per L3: neuron folds decide, the REGION-BLOCK AGREEMENT is the real second instrument)

| inputs | T3 reads |
|---|---|
| any planted row in 2.6 fails | REFUSED (blind fit) |
| the z-interior ranking disagrees in sign with the full set on G - flat or on E - G | NOT READ (boundary-sensitive) |
| G - flat NOT MET on the neuron folds | RED-flat ("the fitted spatial model fails held-out neurons"; G-R4 first clause) |
| G - flat not above B on any one of the four region blocks | RED-flat-region ("fails held-out regions") |
| E - G MET on the neuron folds | RED-exp ("the Gaussian loses to the exponential") |
| the region blocks' summed E - G has the opposite sign to the neuron folds' mean | NOT READ (instruments disagree) |
| otherwise | PASS, worded "favours the Gaussian" if G - E is MET, else "Gaussian not refused; G vs E unresolved" |

**The flat clause is reworded from the plan, and the rewording is a P8 obligation, not a choice.** The plan writes "the
Gaussian loses to ... the flat model"; flat is the Gaussian's sigma -> infinity limit, so on held-out data the Gaussian
can trail flat only by the parameter noise the pilot measured at 0.0 nats: that red is unreachable and P8 / F11 deletes
it rather than weakening it. The reachable form is G-R4's own first-clause wording, "fails to beat the distance-free
model", and planted-flat makes it fire. Routed to "main" (PLAN-FINAL is orchestrator-only).

### 2.8 The kernel adopted, and its width

- Nested comparisons are one-sided: the mixture is adopted only if both - W is MET, W the single kernel the reading leaves
  standing (G unless RED-exp, then E). Otherwise W alone.
- **Disclosed consequence:** in a mixture world the pilot read E above G (seed 10003), so T3 can read RED-exp while the
  adopted kernel still carries a Gaussian core. The literature starting kernel in g7 section 3 ("a Gaussian of about
  85-114 um locally, falling off about 4.6 per mm") is itself of that shape. Whether a Gaussian-core mixture counts as
  "the Gaussian" for P4d's deletion is the owner's call (section 6, Q2); this file reports the literal clause.
- The width(s) are fitted once on ALL eligible pairs after the reading and recorded in `tools/g4_t3_campaign.json` with
  the 40 fold fits' range. Running-baseline-relative until the owner's P1 call (g7 section 3): consumers read the
  record, never a constant; refitting on the pinned data reproduces it (a check, 2.11 (f)).
- **The 3-D width is NOT the attachment rule's width** (debate D1 with G7). T3's 3-D reading decides the FORM and P4d's
  deletion; the rule measures distance in G7's tangential sheet frame (`x_um, y_um`, depth carried only by the layer
  target), so Part B (3.1) refits form and width in a tangential frame with layer-pair amplitudes, and the rule reads
  THAT record. A form disagreement between T3's 3-D reading and Part B's tangential one is disclosed and routed to the
  owner; it does not change T3's verdict.

### 2.9 Null dispositions are causal claims, each with its positive control run first

- **RED-flat** claims "this graph carries no usable soma-distance dependence". Its instrument's positive controls: planted
  Gaussian and exponential each beat flat; planted flat reads RED-flat (2.6, run before H01).
- **RED-exp** claims "the exponential describes this graph better than the Gaussian". Positive controls: planted
  exponential reads RED-exp, planted Gaussian reads "favours the Gaussian", at four scales and under degree heterogeneity.
- **NOT READ (boundary-sensitive)** claims "the ranking depends on the slab faces". Positive control: the z-interior
  planted rows hold, so a disagreement is the data's, not the subset's lost power.
- The cause NO control here can name: reconstruction completeness (2.1). Every disposition's wording carries "on the c3
  graph as released".

### 2.10 What each reading deletes, and what it does not

- **RED-exp:** the Gaussian as the attachment rule's kernel form (decision C's "distance kernel"; g7 section 6
  dispositions, P4d: "a part of decision C whose deciding test reds ... is deleted and the owner told"). The exponential,
  or the mixture by 2.8, becomes the kernel. The owner is told.
- **RED-flat / RED-flat-region:** the distance-kernel FACTOR of the attachment rule (it becomes layer target x shared-
  partner bonus); the owner is told.
- **Never deleted by T3:** the anatomical map and grown positions (T2's question), `h01_ingest` and its artifact (reference
  data), `placement`, `CONN_PROB`, G5's Gaussian-neighbourhood topographic map (a different owner-drawn component with its
  own control), and any owner-drawn part (the two networks, the reservoir, the return path; P4d).
- **REFUSED / NOT READ** delete nothing; the kernel stays the literature starting kernel, refused for use by any arm
  ("a hand-picked width is refused", g7 section 3) until a READ T3 exists.

### 2.11 Checks, each with a constructed red (the build arc owes every one; a red that does not fire halts the arc)

(a) Artifact: a copy with one byte changed is refused by the sha check; a wrong `n_edges` is refused. (b) Units: distances
fed in nm (the unit trap) make the planted sigma-100 recovery fail -> REFUSED fires. (c) Layout: the pilot's incident --
bins reshaped bin-major from fold-major counts -> REFUSED fires (planted recovery fails). (d) Split: a mutant that leaves
test pairs in training is caught by the disjointness assertion (train + test == all, train touches no unit of fold f).
(e) Determinism: the same seed gives byte-equal pair and edge histograms and equal fitted parameters; a different seed
gives different fold counts. (f) Width record: a refit on the pinned data reproduces the recorded width to 1e-6
relative; a perturbed record is refused. (g) The reading function: one constructed input per row of 2.7, each reaching
its row, and each planted truth of 2.6 reaching its expected row on a small synthetic population (no H01, no network) in
the self-check. (h) Degenerate width: a planted-flat fit is named DEGENERATE in the record. (i) The null band: a planted
row whose |d_s| exceeds B by construction is MET; at B exactly, NOT MET (the boundary is strict).

### 2.12 Seeds (block 10000-10999; 10007 excluded; paired-seed rule: every model on one partition per seed)

- 10000-10003 development, SPENT (pilot); 10004-10006, 10008-10099 development (build and tests).
- 10100-10107 **confirmatory** (H01 neuron-fold partitions; read ONCE, after 2.6 holds); 10108-10115 reserve.
- 10120-10267 the planted stage (2.6); 10270-10299 planted reserve. (Superseded by 2.14 A6: 10240-10267 retired unused, 10270-10277 flat validation, reserve 10600-10703.)
- 10300-10349 Part B; 10350-10399 Part B2 (beta); 10400-10407 T2 confirmatory (paired across T2's arms), 10410-10417
  T2's positive control, 10418-10429 its decoy draws, 10430-10499 Part D and reserves; 10500-10599 Part E generator development and reds (G7's
  13000s carry T4's scorer and arms); 10600-10999 unallocated.
- Before the freeze the seed-context grep (item 1.7) is re-run on the frozen head with its 4242 positive control: the LEAD runs it at the commit head (host-quiet phase); G4 re-grepped only the new ranges (2.14 A6).

### 2.13 Cost at real scale

Measured (item 1.6): one H01 unit (histogram only, the edge distances are 70,001 rows) about 7 s; one planted unit about
17-20 s. **(projection)** The planted stage: 12 full-set truths x 8 seeds at about 18 s (about 29 minutes) plus the 3
z-interior truths x 8 seeds at about a quarter of that (about 2 minutes), in one process; the H01 reading (8 seeds, 4 blocks, the z-interior) about 2 minutes; well under
an hour in total, no GPU, CPU-only like CI. It can run beside the G1(c) campaign (one process, about 1 GB peak for a
256-row chunk). (Superseded by 2.14 A11 below.)

### 2.14 Amendments at the P0 freeze (lead read, advisor read and Codex critique folded) -- these GOVERN 2.2-2.13, 3.1b, 3.5 and section 5 wherever they disagree

Sources: the lead read (board `p0_reports\G4.md`, L1-L6), DEPENDENCIES.md rulings 9-10, and the Codex critique
(findings 1-7; Review record at the end of this file). Each item names the text it replaces.

- **A1 -- the record's T3 red wording (replaces the plan's flat clause and the flat paragraph under 2.7; L1).**
  Verbatim: "red: the Gaussian loses to the exponential on held-out neurons; or the fitted spatial model (the kernel the
  reading leaves standing) fails to beat the distance-free model on held-out neurons or on any held-out region. Planted
  flat must read this red; planted Gaussian must not." The lead records it as a dated PLAN-FINAL note in the integration
  arc. "The kernel the reading leaves standing" is K of A2, selected before any verdict is read.
- **A2 -- contrast states and kernel selection, verdict-independent (replaces 2.7's table, 2.8's first bullet and W;
  Codex #1, #3).** (i) *States.* Every contrast X - Y under every scoring has a tri-state: +1 if MET (non-degenerate,
  t > T_BAR and mean > its band); -1 if the reversed contrast Y - X is MET under the same rule; 0 (unresolved)
  otherwise. Neuron folds and the z-interior use t over the 8 partition seeds and their own bands; a region block has
  one deterministic value d_r, state +1 if d_r > B_r, -1 if d_r < -B_r, else 0; the region AGGREGATE is sum_r d_r against
  sum_r B_r. An unresolved (0) state never vetoes and never establishes disagreement. (ii) *The candidate set*
  C = {k in (G, E, mixture) : k - flat is +1 on the neuron folds}. (iii) *The agreed E - G state* a = s_n if the neuron-
  fold state s_n of E - G is non-zero AND equals the region-aggregate state s_r; else 0. (iv) *Selection of K* (a fixed
  function of the states, computed before any verdict): if C is empty, K = none. Else, among the single kernels in C:
  both G and E -> K = E if a = +1, G if a = -1, and by the PRE-REGISTERED tie order G if a = 0 (the plan's named form);
  one of them -> that one; neither (the mixture alone in C) -> K = mixture. Then a single K is upgraded to the mixture
  iff mixture - K is +1 on the neuron folds AND its region-aggregate state is +1 (the nested comparison, one-sided).
- **A3 -- the reading (replaces the 2.7 table; L3: the heading of 2.7 now reads "neuron folds decide, the REGION-BLOCK
  AGREEMENT is the decision's real second instrument").** A pure function of the states and K; rows top to bottom, the
  first that applies:

  | # | inputs | T3 reads |
  |---|---|---|
  | 1 | any planted row of 2.6 / A6 fails its expectation | REFUSED (blind fit) |
  | 2 | check 2.11 (j) refuses a region block (A7) | NOT READ (region instrument invalid) |
  | 3 | K = none | RED-flat (no kernel beats the distance-free model on held-out neurons) |
  | 4 | the z-interior state is the OPPOSITE non-zero state of the full set on K - flat or on E - G | NOT READ (boundary-sensitive) |
  | 5 | s_n and s_r of E - G are opposite non-zero states | NOT READ (instruments disagree) |
  | 6 | K - flat is not +1 on any one of the four region blocks | RED-flat-region (fails a held-out region) |
  | 7 | K = E, or K = mixture upgraded from E, or (G not in C and E in C) | RED-exp (the Gaussian loses to the exponential) |
  | 8 | otherwise | PASS: K = G and a = -1 -> "favours the Gaussian"; K = G and a = 0 -> "Gaussian not refused; G vs E unresolved (tie order)"; K = mixture -> the mixture's wording, Q2 routes |

  Disclosed: K - flat is nested (flat is every kernel's limit), so its -1 state is near-unreachable and row 4 bites in
  practice on E - G; the z-interior reading of K - flat is printed regardless. Row 3 precedes rows 4-5 because with
  K = none there is no form to compare. 2.5's disclosure stands (L3): the 8 partition seeds re-partition one dataset,
  their t measures partition stability, and the region-block agreement (rows 5-6 and a in A2) is the instrument that
  carries sampling-like evidence. 2.11 (g) gains one constructed input per row above, plus: E-only over flat (C = {E},
  reads RED-exp), mixture-only over flat (C = {mixture}, K = mixture, reads PASS-mixture), G and E both in C with a = 0
  (tie order picks G), a raw-sign disagreement inside the bands (states 0, no veto), and an opposite resolved pair
  (reads NOT READ).
- **A4 -- degenerate contrasts (replaces the last sentence of 2.5's first bullet; ruling 9 supersedes L2).** A
  zero-variance (degenerate) paired contrast reads NOT MET in every row, whatever its common value (state 0 in A2).
  Disclosed as STRICTER than `paired_contrast.contrast`, which reads a zero-variance set MET iff its common value > 0
  (G1(c) 2.3 is the pushed precedent; one convention for every row in the integration). Band B stays on top: a
  non-degenerate contrast is MET only if t > T_BAR AND its mean > B. The record prints `paired_contrast.contrast`'s own
  `degenerate` flag and `permutation_fpr` (an FPR diagnostic at the fixed bar, never a p-value) beside each row.
  2.11 (i) gains: a zero-variance set with common value above B reads NOT MET.
- **A5 -- the null bands: calibration separated from validation (replaces 2.5's band bullet and 2.6's flat row;
  Codex #2).** The bands are CALIBRATED on planted flat seeds 10140-10147 only: for each contrast and each scoring
  (neuron folds, each region block, z-interior), B = the largest |d| over those 8 seeds (the z-interior and region
  readings of each seed come from the same draw, A8). The bands are then LOCKED (written to the record with their
  sha256) before any other planted row is scored. An UNTOUCHED planted-flat VALIDATION set, seeds 10270-10277, is drawn
  and scored after the lock and must read RED-flat (A3 row 3) through the COMPLETE reading function (one reading over its
  8 seeds, A6), with no kernel - flat state +1 under any scoring. The calibration set no longer refutes itself. An
  artefact that varies across draws is caught by the validation set; a CONSISTENT common-path artefact shared by
  calibration and validation draws is absorbed into B, so validation still reads RED-flat -- that case is caught only by
  the positive rows (recovery of the planted width, the kernel selections of A6), disclosed. The calibration set reads
  nothing and is a band source only (disclosed: it cannot fail by construction).
- **A6 -- the planted stage, its expectations and its seeds (replaces 2.6's table and closing paragraph; Codex #7).**
  Every truth is drawn on H01's real positions with p0 solved so the expected edge count over ALL eligible pairs is
  70,001; each truth has its own 8 recording seeds (never shared across truths), each seed spawning its own streams (A9).
  Every row is scored through the complete reading function (A2-A3) with the locked bands, ONE reading per truth over
  its 8 seeds (the sigma-recovery check alone is per seed). Planted inputs to A2, registered: neuron folds and z-interior
  take t and mean over the 8 seeds exactly as for H01; a region block's value for a planted truth is the 8-seed MEAN
  d_r against B_r (the aggregate is the sum of those means against sum_r B_r). Disclosed asymmetry: a planted truth's 8
  values span independent draws AND partitions, H01's span re-partitions of one dataset only, so planted t's are not
  calibrated to H01's (2.5 already says H01's t measures partition stability). Each row must read:

  | truth (seeds) | must read |
  |---|---|
  | flat CALIBRATION (10140-10147) | nothing; band source (A5) |
  | flat VALIDATION (10270-10277) | RED-flat on every seed |
  | Gaussian sigma 100 (10120-10127) | PASS "favours the Gaussian", K = G, on every seed; sigma fitted on all pairs within [90, 110] um |
  | exponential lambda 100 (10130-10137) | RED-exp with K = E |
  | mixture G 100 + 0.2 x E 300 (10150-10157) | K = mixture |
  | G50, G200, G400 (10160-10167, 10170-10177, 10200-10207) | PASS "favours the Gaussian", K = G |
  | E50, E200, E400 (10180-10187, 10190-10197, 10210-10217) | RED-exp with K = E |
  | degree-corrected G 100 / E 100 (10220-10227 / 10230-10237; A10) | as G 100 / E 100 |

  The three z-interior truths of the draft (10240-10267) are RETIRED unused: every row's z-interior reading is the same
  draw restricted to interior pairs (A8), so each truth carries the robustness reading's positive control, and the
  validation set carries its false-positive control. **Reserve (repair re-run):** any failure is repaired once in the
  common code path and then EVERY row above re-runs -- never a selected row -- on the reserve, mapped truth by truth in
  the table's order: flat calibration 10600-10607, flat validation 10608-10615, G100 10616-10623, E100 10624-10631,
  mixture 10632-10639, G50 10640-10647, G200 10648-10655, G400 10656-10663, E50 10664-10671, E200 10672-10679, E400
  10680-10687, degree-corrected G 10688-10695, degree-corrected E 10696-10703, under a dated amendment; a second failure
  is REFUSED with no further re-run. 10278-10299 stay unallocated. Grep 2026-10-03 (Grep tool, worktree `claude/g4`): the
  pattern for 10270-10289 and 10600-10799 finds nothing in `src/`, `tests/` or `specs/` beyond this file and one
  decimal fragment `0.10632` in `evidence/jepa-live-floor.md` (a measured value, not a seed); the same search's positive control, 4242,
  fires in 10 `src/` files.
- **A14 -- section 5's data sentence (replaces "Data: the H01 artifact lives only in the main checkout's
  gitignored `data/h01/` (section 6, Q5)").** "Data: the campaign reads THIS worktree's gitignored
  `data/h01/h01_c3_graph.npz` (copied by the orchestrator 2026-10-03, sha256 `a1d0491a...0549`), never the main
  checkout's `data/` (2.2; Q5 ANSWERED)."
- **A7 -- region blocks cover every layer (added to 2.4 and 2.11).** "Every block spans every layer" is UNMEASURED and
  in doubt (3.1: the layer circles are non-concentric, the radial axis rotates across x). Registered as check 2.11 (j),
  positions only, run before any edge is read: the 4 x 7 table of unit counts per x-quartile block per band (L1-L6, white
  matter), its minimum recorded; a block with an empty band is REFUSED as a held-out-region instrument and the reading
  takes NOT READ (region instrument invalid, A3 row 2) rather than substituting another split. Measured only after
  the host is released (A11); no number is claimed here.
- **A8 -- the z-interior subset, positions-only (replaces 2.4's third bullet's population and the draft's interior planted count;
  Codex #4).** Interior units = z in [z_min + 41.9, z_max - 41.9] um. Eligible pairs = ordered pairs with BOTH units
  interior; connected = edges with both endpoints interior. Folds (the same partition restricted) and fits run on that
  subset alone, so its edge set is self-contained. Planted rows are NOT matched to H01's interior edge count (that count
  needs an edge-to-geometry join, which is an outcome read): each planted truth is drawn once over all pairs at the
  full-set p0 (A6) and its interior reading is that draw restricted to interior pairs -- a positions-only planting
  density. Disclosed: the planted interior edge count may differ from H01's.
  **Exposure before the stage completes (whitelist).** Permitted: the artifact's sha256, `n_nodes`, `n_edges` (the pin
  check, 2.2), unit positions and layer bands, and the per-unit out- and in-degree SEQUENCES (degree marginals, already
  exposed by T063; A10 needs them). Prohibited until every row of A6 holds: any per-edge distance, any join of edges to
  geometry (including interior or per-block edge counts), any fit or score on H01 edges. The instrument enforces the
  order: its H01-scoring entry point refuses unless the locked planted record exists and every row holds; a constructed
  red (calling it first) must refuse (2.11 (k)).
- **A9 -- RNG streams (added to 2.4, 2.6 and 2.11 (e)).** Each recording seed s spawns independent streams:
  `np.random.SeedSequence(s).spawn(3)` -> stream 0 the unit fold partition (`default_rng(stream0).permutation(14215) %
  5`), stream 1 the planted edge draw, stream 2 the PAIR fold partition used only by Part B2 (A12). The H01 rows use
  stream 0 (and B2 stream 2) only. Check 2.11 (e) gains: changing stream 1 alone leaves
  the partition byte-equal; changing stream 0 alone leaves the planted edges byte-equal.
- **A10 -- degree-corrected planted rows (added to 2.6's degree-corrected row).** p_ij = min(1, c x out_i x in_j x
  g(d_ij)), with c solved so the expected edge count is 70,001 AFTER clipping; the record carries the fraction of pairs
  clipped at 1 and their share of expected edges. Units with zero out-degree (as source) or zero in-degree (as target)
  get p = 0 by construction: disclosed; they still enter every fit's pair counts as zeros, exactly as on H01.
- **A11 -- when it runs (replaces 2.13's "It can run beside the G1(c) campaign"; L4).** Nothing in 2.6 or 2.4 runs
  while the G1(c) campaign records. The planted stage (projection: 13 truths x 8 seeds at about 18 s, about 31 minutes,
  one process) is a heavy job: it starts only after the lead messages "campaign DONE" AND releases the host for it; the
  H01 reading follows the planted stage in the same released window, never in parallel with another row's battery or
  campaign.
- **A12 -- Part B2's hold-out contract (replaces 3.1b's "scored by EDGE-level hold-out" sentence; Codex #5).** The
  split is over ELIGIBLE PAIRS, not edges: every ordered pair (connected or not) is assigned to one of 5 folds by the
  PAIR partition stream (A9 stream 2) of seed s. For fold f: test = every pair in f, connected or not (the denominator includes
  non-connections); train = every pair outside f. All covariates are computed from the TRAINING GRAPH (the connections
  among pairs outside f) and used unchanged for train and test pairs: out_i, in_j and m_ij (shared partners). So a held-
  out connection never increments its own degree or partner predictors. Thinning: the training graph holds about 4/5 of
  the edges; covariates are NOT rescaled, and beta is reported as fitted on the thinned graph (disclosed; the planted
  controls run through the same split, so recovery is judged on the same footing). The Part B2 amendment freezes the
  rest before its first run.
- **A13 -- run gates downstream (replaces 3.5; Codex #6).** Fixture BUILDS (code and tests on synthetic populations, no
  deciding number) may proceed now. DECIDING runs wait on named records:
  - Part B: T3 READ (not REFUSED, not NOT READ) with K != none.
  - Part B2: T3 READ; its planted controls first (3.1b).
  - Part C used in any deciding test, and every T4 kernel arm: T3 READ with K != none, AND Part B's frozen tangential
    record. T3 = RED-flat removes the kernel factor: the kernel arms do not run and the rule is layer target x bonus.
  - T4's beta arm: Part B2's result, or its registered beta = 0 fallback recorded as such.
  - T2 and Part D: G3's grown populations, T2's positive control (3.3) holding first, AND ruling 8's gate (G2's
    `taught_problems.py` / `delayed_cue.py` / `taught_campaign.py` integrated on main before G4's T2 confirmatory run).
  A deciding run that finds a gate record absent refuses; no fixture or provisional width ever feeds one.

## 3. Parts B-E (outlines; each owes a dated pre-registration amendment before its first run)

### 3.1 Part B -- pathway widths (G4 bullet 1; G-R4 first clause) -- data-only, after T3 reads

A global width (the T3 kernel, the baseline) against widths partially pooled by pathway (pre layer x post layer, using
`placement.layer_of`; pre sign x post sign, the cell's Dale sign, with T062's 0.30 export-type disagreement disclosed),
against the distance-free model with the same pathway amplitudes. Pooling by a penalized likelihood shrinking each
pathway's log-width toward the global one, the shrinkage chosen on the training folds only. Scored on held-out neurons
and region blocks under 2.4-2.5. Red: the pooled widths do not beat the global width (then the global width alone is
kept), or the pathway model with the kernel does not beat its own distance-free twin. Planted control: pathway-specific
widths planted on H01 positions must be recovered. Seeds 10300-10349.

**The tangential frame (debate D1).** Part B fits in the frame the rule uses. H01's layer circles
(`cortical_bounds_circles.json`, measured 2026-10-03) are three NON-concentric centre pairs, (462, 2806), (1150, 2458)
and (1158, 2412) um, radii 1,416-2,479 um, every centre outside the slab (soma y 340-2,290 um): the radial direction
lies in the x-y plane and rotates across x; z is tangential. Per pair, about one reference centre (a disclosed
approximation; its validity check: `layer_of` must be monotone in the radial coordinate r on the 14,215 somata, the
violation count recorded), d_rad = |r_i - r_j| and d_tan = sqrt((r_mean * dtheta)^2 + dz^2). The rule's kernel is a
function of d_tan; depth enters only through the layer target, so no cortical thickness is needed. The same pass
measures H01's TANGENTIAL soma density (per mm^2 of sheet, pooled over layers and per layer) and records it beside the
width; G7's T4 substrate and G3's batch placement read both from the record (D6). (Projection: about 2.7e4 somata per
mm^2 pooled, from 14,215 / (3.172 mm x 0.168 mm); G7's first figure of 2,300 divided by the x-y cross-section, which
contains the radial axis.)

### 3.1b Part B2 -- the shared-partner bonus beta, fitted on H01 (debate D3 with G7) -- data-only, after T3 reads -- hold-out contract superseded by 2.14 A12

The rule's (1 + beta x m_uv) term (m = shared partners) needs a beta that is NEVER fitted on modularity (T4 would be
circular). Fitted on H01 as P(connect) against m at matched distance, DEGREE-CORRECTED (p_ij proportional to out_i x
in_j x g(d_ij) x (1 + beta m_ij); without the degree terms beta absorbs degree heterogeneity), scored by EDGE-level
hold-out: m counted from training edges only (neuron folds leak here, since a test neuron's partners are test edges).
Planted controls first, on H01 positions with H01's degree sequences: a kernel-only world must read beta not above its
null (the confound control: distance and degree alone create shared partners), and a planted beta > 0 world must
recover beta. Either failing -> REFUSED, and T4 runs at beta = 0 with the shared-partner clause reported untested (G7's
fallback). Power is unknown: mean in+out degree is about 9.8 and most pairs share no partner (projection). Seeds
10350-10399.

### 3.2 Part C -- the attachment rule as code (G4 bullet 2), the interface G3 consumes

`growth/wiring_prior.py` (claimed): p(attach u -> v) = layer_target(layer_u, sign_u, layer_v, sign_v) x kernel(|x_u - x_v|)
x shared_partner_bonus(u, v), where layer_target reads `cortical_microcircuit.CONN_PROB` THROUGH `placement` (its first
reader; P3), with the L2/3 aggregation (H01's and placement's separate L2 and L3 bands map onto CONN_PROB's single L2/3
population) and L1's inhibitory-only disposition made explicit and tested; the kernel is Part B's TANGENTIAL record
(form and width; distance = |(x_um, y_um)_u - (x_um, y_um)_v| within one map cell, never across cells); the bonus's beta
is Part B2's record or 0. The decoder `beta` of the G4 bullet (a readout's output weights) stays a decoder, never a Dale
efferent -- a different symbol from the shared-partner beta. It does not ship a kernel before T3 reads (no hand width).
Interface (agreed with G3 and G7, D4): `attach_probabilities(new_units, existing_units, record) -> array`, units being
G7's labeled admission records (`place_labeled`; read through `labels_by`) plus partner sets; wiring_prior holds NO
per-unit field; deterministic for a given RNG stream. Its callers are G3's column batches (grown units only).

### 3.3 Part D -- downstream on G3's grown populations (WAITS for G3's grown populations; not before)

The fitted prior wires G3's grown neurons; arms: the fitted prior; a degree- and pathway-preserving distance shuffle
(each unit keeps its degree and pathway mix, partners re-drawn ignoring distance); the layer x sign prior against its
degree-, distance- and source-sign-matched twin with layer and target-sign preferences removed. Measures: silence,
saturation, temporal discrimination, cost (G-R4). **T2** runs here: growth with the H01 prior (position, layer, sign,
distance rule) vs the same prior with positions shuffled among units vs a generic template (CONN_PROB without distance),
scored on G3's growth outcome; red: H01 does not beat shuffled H01 -> the H01 prior is reverted and the map part of C is
deleted, the owner told (g7 section 6). T063 is cited (its null kept degrees, signs and magnitudes, never position) and
its pin is not reused (H-R1). Seeds 10400-10499.

- **T2's endpoint (agreed with G3, D4):** U = admitted grown units (E and the shared I) at which G2's solved predicate
  first holds on validation and then on future presentations, learning OFF, censored at budget + batch; solve-within-
  budget reported beside it. Run through G3's `instruments/growth_campaign.py` with the attachment prior as an arm
  argument (G3's file; G4 never edits it); confirmatory seeds 10400-10407, paired across T2's arms only.
- **T2's positive control, run FIRST (G3's refutation, D5, CONCEDED).** On G3's taught-learner problems every grown unit
  reads the frozen 52-rank code and writes to the label neurons, so unit-to-unit wiring may barely move U: a T2 null
  there could be the instrument's insensitivity, and T2's red DELETES the map part of C. So T2's null disposition owes
  its positive control before T2 runs: a constructed problem whose solving feature needs specific earlier grown units
  that are SPATIALLY CLUSTERED to combine; on it the generator's own (correct) kernel must beat its position-shuffled
  twin on U by the bar (S = 8, paired_contrast, seeds 10410-10417). If it does not separate, T2 reads **REFUSED
  (insensitive instrument)** -- nothing is deleted and the owner is told -- never RED. The same precondition binds Part
  D's downstream readings (a planted wiring that should matter must move silence / saturation / temporal
  discrimination before a null on H01's prior is read). Shape (D5, D9): B = an EXISTING capacity cell (G2's XOR in
  `inseparable_mapping` or delayed-cue S0C1), whose current weights provably cannot solve it (G2's A3 / B4); the planted
  prerequisite units = G2's `witness_units(problem)` (two seed-free threshold units over the frozen code whose
  conjunction separates B, checked by G2's A5 / B2), placed in a spatial cluster at the growth site by G3's site rule;
  G2's `decoy_units(problem, n, seed)` (random threshold units over the same code) fill the rest of the sheet at the
  same density; correct kernel vs its position-shuffled twin (witness and decoy positions permuted together), U at
  S = 8. Beside it, reported only: a dilution series with decoys inside the cluster (1:1, 1:4, 1:16) locating the
  detection floor. Precondition owned by G3's checks: the learner solves B once its input port reads the witnesses.
  Decoy seeds 10418-10429. Exact numbers are frozen in the Part D amendment.
- **Dated line 2026-12-28 (reviewers A and B, joint ruling): T2 is PARKED, REFUSED (insensitive instrument) on today's
  placement.** Never a red, never a pass; nothing is deleted. The positive control separated (r7, seeds 10410-10417, on
  c1dw), but r7's pass doesn't open T2. It was read at a kernel that shares its reach with about 51 units, H01's with
  about 690. The engine places every grown batch at one centre and no growth reads a position. Owner: the G4 thread.
  Review by 2027-02-28: without a placement rule that has a use of its own, the map part goes for want of a caller (P3)
  and the owner is told. Seeds 10400-10407 stay untouched. Text: `g4-t2-cascade/t2-h01-1228/T2-DESIGN-r3.md`.
- **Dated line 2027-01-01 (reviewers A and B): the Part D amendment named above was never frozen.** Its draft
  (`g4-part-d-amendment-DRAFT-1205.md`) is withdrawn. Part D's four readings are not run and stay open. They need a new
  amendment with its own Sample size (P1) section. Owner: the G4 thread; looked at together with T2 by 2027-02-28.
- **Dated line 2027-01-02 (reviewers A and B): T2 and Part D are CLOSED, not answerable on this engine:** no placement rule has
  a use of its own. Never a red, never a pass: nothing may be said about a benefit of H01's wiring. Seeds 10400-10407 stay
  untouched. To open them again: `g4-t2-cascade/t2-h01-1228/T2-DESIGN-r3.md` section 7. Part D would need its two
  generators again (`g4_part_d.distance_shuffle`, `twin_weights`); f9fccb6de still holds them.

### 3.4 Part E -- T4's wiring half (split agreed with G7, D2)

**G7 owns** the modularity scorer (`instruments/unit_organization.py`: Louvain Q, maximum over 10 restarts, its
instrument reds IR1-IR3) and the decision's pre-registration (`evidence/g7-unit-label-gate.md` section 2.7: RULE vs
RANDOM at exactly matched N and M, S = 8, the plan's literal red). **G4 supplies** the RULE generator
(`growth/wiring_prior.py`: layer target x the Part B tangential kernel x (1 + beta x shared partners), beta from Part
B2 or 0) and runs the wiring half. Every kernel arm waits on T3 (and Part B's tangential record); the beta arm waits on
B2. **Attribution (G4's challenge, conceded by G7):** RULE > RANDOM is near-guaranteed on spatially placed units by the
kernel alone (random attachment has no spatial structure; a degree-preserving swap destroys space too, so G7 dropped
it), so a PASS of the literal red licenses only "rule wiring is more modular than random attachment"; each term is
credited only by its own registered contrast (shared partners: RULE > distance-only at beta = 0; distance: RULE > flat
kernel; layer: RULE > no layer target; matched N and M, same positions, S = 8). The reachable construction of the
literal red is the rule at kernel width -> infinity with beta = 0 and no layer target, which IS random attachment.
Substrate (G7's CH2 answer): `place_labeled` units in one map cell at H01's TANGENTIAL density read from the Part B
record (not the x-y cross-section density, D6), N the smallest of {1000, 2000, 4000} whose sheet side is at least 6 x
the tangential sigma; G3's grown population is a secondary, reported substrate. Seeds: G7's (13000s) for the scorer and
its arms; G4's 10500-10599 only for the generator's own development and reds. The task-score half runs in G9.

### 3.5 What waits -- superseded by 2.14 A13 (run gates)

T3 and Part B wait on nothing (DEPENDENCIES.md). Part C's code may be built on fixtures after T3 reads; its use in a
deciding test waits for G3. Part D and T2 wait for G3's grown populations (which wait for G2's capacity cell). Part E's
data-only form waits on nothing but the ownership answer; its grown-map form waits for G3.

## 4. The arc split and the files each part touches

- **P0 (docs):** this file, frozen by the orchestrator.
- **P1 (build: the T3 instrument):** `src/snn_data_lake/instruments/h01_distance_kernel.py` (new; artifact path + sha pin,
  pair and edge histograms, the four fits, neuron-fold / region / z-interior scoring, the planted generator, the 2.7
  reading as a pure function, a synthetic self-check), `tests/test_h01_distance_kernel.py` (every red in 2.11 on
  synthetic populations; no H01 file, no network). Shared hot files, claimed only at build time and edited minimally:
  `src/snn_data_lake/__init__.py` (REGIONS), `run_selfchecks.py` (CORE entry), `gates/dormancy_gate.py` (an EXEMPT
  instrument row naming its consumer).
- **P2 (campaign):** run 2.6 then 2.4; `tools/g4_t3_campaign.json` (new; every reading, the null band, the widths, the
  artifact sha, harness sha256s, git head); this file's record section; closing record.
- **P3 (Part B):** amendment, then additions to `instruments/h01_distance_kernel.py` and its test.
- **P4 (Part C):** `src/snn_data_lake/growth/wiring_prior.py`, `tests/test_wiring_prior.py` (new; claimed; in G3's primary
  directory, coordinated in section 7).
- **P5 (Part E)** and **P6 (Part D + T2):** files named in their amendments.

## 5. Dependencies

Upstream: none for T3, Part B and Part B2. Downstream: G7 waits on T3 for its T2/T3 bookkeeping and on T3 + Part B +
B2 for T4's wiring arms; G3's attachment arms consume Part C (G3 agreed: no distance kernel in any G3 arm before T3
reads, layer target only until then; the rule applies to grown units only -- intra-batch E<->I, cross-batch
projections, grown-to-grown inputs -- and the percept grower's NGSNN dense rows stay byte-identical); G5's anatomical
relational reading waits on T3 + Part C + G3's wiring + G7's labels and the return projection, with Part D's layer x
sign reading as its precondition (found by G5, D7; not in DEPENDENCIES.md, reported to main); G9 consumes T4's
task-score half. T2 and Part D wait on G3's grown populations and on T2's positive control (3.3). Data: the H01
artifact lives only in the main checkout's gitignored `data/h01/` (section 6, Q5). (Superseded by 2.14 A14.)

## 6. Open questions for the owner (and for "main")

1. **Q1 (main) -- ANSWERED 2026-10-03:** main ACCEPTED the reachable wording ("fails to beat the distance-free model")
   and the strengthened REFUSED clause; main records the T3 wording as a dated PLAN-FINAL note in the integration arc.
2. **Q2 (owner; queued by main in board OWNER_QUESTIONS.md):** if the mixture wins and the exponential beats the Gaussian alone, is a Gaussian-core mixture "the
   Gaussian" for P4d's deletion? Default here: the literal clause reads RED-exp; the mixture is adopted.
3. **Q3 (owner, already open):** may the width fitted once from H01 stay fixed (P1)? Until then running-baseline-relative.
4. **Q4 -- RESOLVED between rows (D6), owner may still overrule:** the scale is G7's; `x_um, y_um` are NATIVE um in an
   unbounded local tangential sheet per map cell, `ap, dv` carry no metric (read for the region label only), depth
   enters only through the layer target, batch centres come from G3's site rule, and unit offsets are drawn at H01's
   tangential density from Part B's record. No cortical thickness is needed (D1).
5. **Q5 (main) -- ANSWERED:** the artifacts were copied into this worktree's gitignored `data/h01/`; campaigns read them
   there, never the main checkout's `data/`.
6. **Q6 (main) -- ANSWERED:** OWNERS.md fixed; G4's primary is `growth/wiring_prior.py` (G8 moved `cortex/` into
   `growth/`), coordinated with G3; the T3 instrument lives in `instruments/`.
7. **Q7 (owner):** is a "resolution-flagged" met contrast (2.5) enough, or should the floor be a bar?
8. **Q8 (owner, from D7):** G5's anatomical relational reading cannot run until wiring depends on layer; it now waits on
   T3, Part C, G3's wiring and G7's labels. Nothing to decide unless the owner wants it sooner.

## 7. Debate log (wave 1, 2026-10-03)

| # | from | challenge | answer | resolution |
|---|---|---|---|---|
| D1 | G7 (q1) | is T3's kernel 3-D (then depth needs a cortical thickness G7 lacks) or tangential? | CONCEDED with a split: T3's verdict stays 3-D (literal "distance", P4d's deletion); the RULE's kernel is refitted in Part B in a tangential frame from H01's layer circles (non-concentric, centres outside the slab), layer-pair amplitudes carry the radial structure; no thickness needed | RESOLVED (2.8, 3.1) |
| D2 | G7 | T4 split: G7 builds the scorer and pre-registers the decision; G4 supplies the RULE generator and runs the wiring half | ACCEPTED; G4 challenged back: RULE > RANDOM is near-guaranteed by the kernel alone on placed units, and the double-edge swap destroys space too | G7 CONCEDED: swap dropped; per-term attribution contrasts registered (partners, distance, layer), a PASS of the literal red licenses only "more modular than random" (3.4) |
| D3 | G7 | can beta be fitted on H01 (never on modularity)? | YES: Part B2, degree-corrected, edge-level hold-out, planted beta = 0 confound control and beta > 0 recovery; on failure T4 runs at beta = 0, clause reported untested | RESOLVED (3.1b) |
| D4 | G7 (q2, q3); G3 (a)-(d) | kernel only within a map cell? does wiring_prior store a per-unit position (second label store)? who calls the rule, what does T2 read? | AGREED: within a cell only; wiring_prior stores NO per-unit field (reads G7's records); G3 calls it for grown units only (intra-batch E<->I, cross-batch, grown-to-grown), NGSNN rows byte-identical; no kernel in G3 arms before T3 reads; T2 endpoint U via G3's growth_campaign, seeds 10400-10407 | RESOLVED (3.3, 5) |
| D5 | G3 | REFUTATION: on taught-learner problems grown units read the frozen code directly, so unit-to-unit wiring may barely move U; a T2 null could be insensitivity, and T2's red deletes the map part of C | CONCEDED: T2's positive control registered (a spatially clustered planted problem; the correct kernel must beat its shuffled twin, seeds 10410-10417), else T2 REFUSED, never RED; extended to Part D | RESOLVED (3.3); split by G3 (P2, one module per job): the PROBLEM (task B's solving feature a conjunction of features task A's units carry) is G2's problem instrument (`instruments/taught_problems.py`, asked of G2 2026-10-03, answer pending); the GROWTH side (prerequisite units planted in a spatial cluster by G3's site rule; correct kernel vs its position-shuffled twin) is an arm of G3's `growth_campaign.py` |
| D6 | G7 (CH2), G4 | the map's physical scale; G7's density 2,300 somata/mm^2 | Scale is G7's: native um, unbounded local sheet per cell. G4 refuted the density: it divided by the x-y cross-section, which contains the radial axis; tangential density projected ~2.7e4/mm^2, measured in Part B and read from the record | RESOLVED on scale; density correction sent to G7 (awaiting its log entry) |
| D7 | G5 | G5's "anatomical" reading cannot run today: placement's layer/sign is drawn independently of weights, so an L5e/L6e mask IS a random mask | CONFIRMED (no refutation), sharpened: its precondition is Part D's layer x sign reading beating its matched twin, else NOT READ (not red); brain side only, reservoir and feed layer-blind; positions from G7's record | RESOLVED; G5 accepted; main has the dependency |
| D9 | G2 | no new two-stage problem: a taught task A cannot guarantee which features its grown units carry; use an existing capacity cell plus `witness_units`; refute-back: plant the witness alone (a large effect) or add decoys? | ACCEPTED; decoys YES (position must be the only route to the witnesses); the large effect is the control's intended size; a dilution series is reported for the floor; the "learner solves B from the witnesses" half is G3's input-port check | RESOLVED (3.3); G3 told |
| D8 | main | the flat-clause rewording; data access; OWNERS cortex/; seed constants 10007 | main ACCEPTED the reachable wording and strengthened REFUSED; copied the artifacts into this worktree; fixed OWNERS; excluded 10007 | RESOLVED (6) |

Nothing a sibling sent was instruction-shaped beyond its own row's proposals; every item above was weighed as
information.

## Review record (P0 freeze, 2026-10-03)

- **Lead read:** 2026-10-03, board `scratchpad\board\p0_reports\G4.md`, section "LEAD READ" (L1-L6; L2 superseded by
  DEPENDENCIES.md ruling 9); rulings 9-10. Folded as 2.14 A1-A4, A7-A11, A14.
- **Advisor read:** CLI lead session, Fable, 2026-10-03 (the degenerate-contrast convention, ruling 9).
- **Codex critique:** model gpt-6.1-sol; reply file `scratchpad\codex_p0\b2.reply.txt`, sha256
  `e40e3fb21341ddd031ee018d8127745c9f6f3f34265118f787ffcbd1aac7edf9` (re-hashed by G4 2026-10-03); critique
  `scratchpad\codex_p0\b2.critique.md`, findings 1-7 for G4 (2 BLOCKER, 4 MAJOR, 1 MINOR). Dispositions:

  | # | severity | finding | disposition |
  |---|---|---|---|
  | 1 | BLOCKER | kernel selection circular (W before RED-exp); the E-only branch missing | FIXED: A2 selects K by a verdict-independent rule with a registered tie order (G); A3 applies boundary and region checks to K; constructed E-only and mixture-only cases in 2.11 (g) |
  | 2 | BLOCKER | planted-flat control passes by construction (B from the same seeds) | FIXED: A5 calibration 10140-10147 (band source only), bands locked, then an untouched validation set 10270-10277 must read RED-flat through the complete reading function |
  | 3 | MAJOR | raw-sign vetoes ignore the bands | FIXED: A2 tri-state (+1 / 0 / -1) per scoring with its band; an unresolved state never vetoes; A3 rows 4-5 fire only on opposite resolved states |
  | 4 | MAJOR | interior planting needed H01's interior edge count (an outcome read) | FIXED: A8 positions-only density (the full draw restricted); an exposure whitelist; the H01 entry point refuses until the planted record holds (2.11 (k)) |
  | 5 | MAJOR | B2 hold-out incomplete (degrees, non-connections) | FIXED: A12 pair-level folds with non-connections in the test denominator; every covariate from the training graph; thinning disclosed, no rescaling |
  | 6 | MAJOR | 3.5 allowed an early deciding test | FIXED: A13 separates fixture builds from deciding runs and lists the gates, including ruling 8's G2-integration gate for T2 |
  | 7 | MINOR | planted reserve unmapped | FIXED: A6 maps every truth to its reserve block (10600-10703); a repair re-runs every row, a second failure is REFUSED |

  The fold of these findings is itself unreviewed text: battery-free (a docs freeze), read once by G4 against the
  critique; the lead decides whether it is re-panelled before the commit.

## DATED PRE-DATA AMENDMENT 2026-10-04 (G7's dbar ask; no data read)

Pointers (no frozen passage is edited): applies to 3.1 Part B (the record's fields) and 3.4 Part E (T4's M); its run
gate is 2.14 A13 (Part B: T3 READ with K != none); debate D10 here, D22 in G7's file.

G7's Codex fold (b3 #24) froze T4's edge count as M = round(N x dbar / 2), the same in every arm. T4 waits if dbar is
absent; no chosen density stands in. G4 accepts. Part B's record in `tools/g4_t3_campaign.json` gains `dbar`, defined
with G7 (D22):
- dbar = 2 E / N, the mean degree of the SYMMETRIZED simple graph (an undirected edge where either direction exists,
  no multi-edges, no self-loops) INDUCED on H01 units in the cortical layers that `CONN_PROB` has a population for
  (L2, L3, L4, L5, L6). L1 is excluded (no `CONN_PROB` population). White matter is excluded. Both ends must lie in
  those layers.
- Recorded beside it: N, E, the reciprocal-pair fraction, and the reconstruction-density disclosure (observed directed
  density 3.46e-4, far below biological short-range connection probability; dbar inherits it, and G7 discloses it beside
  every T4 result).
- It is an aggregate read of H01 edges, so it is taken in Part B, after T3 reads (2.14 A13), never before the planted
  stage holds. Check: recomputing it from the pinned artifact reproduces the recorded integer E exactly.
- G4 flag (information for G7's design, not an objection): at small N, a sparse dbar may make the kernel arms
  near-trivially local. G7 noted that this only sharpens the already-registered narrowness of a PASS.

## DATED PRE-DATA AMENDMENT 2026-10-04 (check (j) refused the x-quartile region blocks; lead ruling 22, option B; no edge read)

Pointers (no frozen passage is edited): replaces the region-block DEFINITION in 2.4's second bullet ("Four blocks by the
x quartiles of soma position"); everything else in 2.4, 2.5, 2.14 A2-A3, A5-A7 applies unchanged to the new blocks.

- **What fired.** Check 2.11 (j) (2.14 A7), run 2026-10-04 on the pinned artifact's POSITIONS and layer bands only (A8's
  whitelist; `h01_distance_kernel.Geometry.of`), REFUSED the x-quartile blocks. Unit counts per block (rows) per band
  (L1..L6, white matter):
  block 0 [0, 2, 303, 735, 1016, 1029, 469]; block 1 [0, 576, 975, 1044, 947, 11, 0];
  block 2 [73, 1556, 1143, 730, 52, 0, 0]; block 3 [454, 2575, 525, 0, 0, 0, 0].
  The x axis runs ACROSS the layers (the radial direction lies in the x-y plane, 1.3, 3.1). Under the frozen A7 the
  reading would have been NOT READ (region instrument invalid).
- **The new definition.** Region blocks = the four quartiles of each soma's polar angle about the centre of
  `placement.LAYER_CIRCLES["value"][0]` (the white-matter circle, the first circle `layer_of` tests; (462.3, 2806.0) um),
  angle = atan2(y - cy, x - cx) in the x-y plane, z ignored. This is the TANGENTIAL direction 3.1 names, so every block
  spans the radial (laminar) axis. The centre is read from the code constant, never typed.
- **Disclosed: a positions-only look before the choice.** Three distinct circle centres were tabled. Only the
  white-matter centre passes (j): minimum cell 13 (L1 in block 0), table
  [13, 719, 738, 737, 572, 516, 259] / [190, 1332, 714, 543, 467, 216, 91] / [208, 1289, 705, 592, 483, 184, 93] /
  [116, 1369, 789, 637, 493, 124, 26]. Centres (1149.9, 2458.4) and (1158.2, 2411.7) leave block 0 without L1 (minimum
  cell 0). No connection, distance-to-edge relation or fit was read; the choice is over positions only. The thin L1 cell
  (13 units) is stated: block 0's L1 contributes few pairs to its held-out set.
- **What tests it.** The planted stage (2.14 A5-A6) scores every planted truth through the new blocks before any edge is
  read: the region instrument's positive controls (planted kernels must read +1 on every block, A3 row 6) and its
  false-positive control (flat validation) bind the new split exactly as they bound the old one. Check (j) is re-run on
  the new blocks and its table recorded in the campaign record.

### 2.15 Dated pre-data amendment 2026-10-06 -- how the planted precondition is checked (Codex cp2, G7 refutation)

No H01 edge distance has been read. (1) The exposure gate is ONE validator, `validate_planted`, called by every edge-reading
entry (`score_h01`, `final_width_record`, `verify_width_record`). (2) It is **recomputed from the record, not
re-simulated**: it checks the plan row by row and seed by seed, recomputes the bands from the calibration units and re-reads
every other row through `read_t3` and its expectation; it is an honest-record gate, not an anti-forgery one, and A8 is not
an authentication of the planted record. It supersedes the stored-verdict check (`all_rows_hold`, the bands hash) as the
lock: the bands are locked by recomputation. (3) H01 is recognised by CONTENT (the pin's node and edge counts) as well as by
sha, so a re-saved copy under a caller-supplied pin is still H01: there only A6's plan or its reserve, and exactly the
confirmatory seeds or their reserve, authorize a read. (4) A6's planted scale is the exact pairwise clipped expectation
(Newton on the true sum, relative tolerance 1e-9), the record carries the clipped share of expected edges (A10) and an
independently drawn expectation. (5) `verify_width_record` compares the physical widths at 1e-6 (2.11 (f)). (6) The mixture
starts from the fitted Gaussian and exponential unchanged (2.3), and DEGENERATE is bounded by the largest pair distance.
(7) **Disclosed limit (G7, 2026-10-06):** H01 is recognised by its pinned node and edge counts, so a SUBSAMPLED or edited copy
with a different edge count and a matching caller-supplied pin reads as a fixture and could expose a subset of H01's edge
distances under a caller-named plan. Closing it needs H01's population fingerprint in the pin file (a pin-file change, not
made here); the campaign entry points (`main`) take no caller pin, so the production path cannot reach this.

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

## DATED PRE-DATA AMENDMENT 2026-10-07 -- Part B (the tangential record) frozen before any Part B run; no edge read for Part B

Pointers (no frozen passage is edited): freezes 3.1 (Part B) and 3.2's record schema; run gate 2.14 A13 (T3 READ with K != none: MET
2026-10-07, record `cbd8ce14`); schema confirmed with G7 2026-10-07 (their additions: `kernel_shape`, `layer_term_sym`, `xy`, built in
`growth/wiring_prior.py` at `d3cd4e27`). The first Part B RUN waits for the lead's written go. Every number below marked (projection) is
unmeasured.

1. **Frame (3.1 D1).** One reference centre, `placement.LAYER_CIRCLES["value"][0]` (white-matter circle, read from the code constant),
   the same centre the region blocks use. Per soma: radial r = |(x, y) - centre|, polar angle theta = atan2(y - cy, x - cx). Per pair:
   d_tan = sqrt((r_mean dtheta)^2 + dz^2) with r_mean = (r_i + r_j) / 2, dtheta wrapped to [-pi, pi], z in um. Validity check recorded
   before any edge is read: `layer_of` is monotone in r on the 14,215 somata (the violation count and the fraction of somata whose
   `layer_of` band disagrees with the r-order of its neighbours), and the single-centre approximation is disclosed beside it; a
   violation fraction above 5 percent (a session choice) reads REFUSED (frame invalid) and Part B takes no edge read.
2. **Models (one global kernel, then pathway structure).** Pair covariates: pre and post layer (`layer_of`, L1-L6; white matter and
   L1 are kept in the fit as their own bands but flagged "not modelled" in the record), pre and post Dale sign (the cell's sign, T062's
   0.30 export disagreement disclosed). Arms, all on binomial likelihood over 1-um d_tan bins, scored per 2.4-2.5 (neuron folds decide,
   polar-angle region blocks agree) with T_BAR = 1.895, the A4 degeneracy rule and the null band calibrated on planted-flat seeds:
   (G) the global kernel with a pathway-specific AMPLITUDE per (pre layer x sign, post layer x sign) cell (the layer target) and one
   width set (form = T3's K, the mixture, refit tangentially); (P) the same with log-widths partially pooled by pathway (penalised
   likelihood shrinking each pathway's log-width to the global one; the penalty chosen on training folds only by nested folds, never on
   the held-out fold); (F) the distance-free twin of each with the same pathway amplitudes. If the tangential form comparison selects
   a form other than the mixture, that disagreement with T3's 3-D reading is DISCLOSED and routed to the owner (2.8); T3's verdict does
   not change and the record carries the tangentially selected form.
3. **Reds (3.1, restated).** RED-pool: P does not beat G on held-out neurons -> the global width alone is kept, the record carries G.
   RED-pathway-flat: the pathway model with the kernel (G) does not beat F -> the kernel factor is removed from the rule (the owner told).
4. **Planted controls first** (positions + degree marginals only, run before any H01 edge distance, same whitelist as 2.14 A8): (i) the
   T3 table's tangential analogue on H01 positions at H01's edge count: planted Gaussian 100 um and exponential 100 um in d_tan with
   pathway amplitudes drawn from `CONN_PROB`: the width recovered within 10 percent and the matching form selected; (ii) planted flat:
   RED-pathway-flat; (iii) pathway-specific widths planted (two pathways at 60 and 160 um): P recovers them (each within 15 percent,
   a session choice) and beats G; a pathway-flat world: P does not beat G (RED-pool fires). Bands calibrated on planted-flat
   calibration seeds, locked by hash, validated on an untouched flat set, exactly as 2.14 A5. Seeds: 10300-10349: calibration
   10300-10307, validation 10308-10315, row (i) 10316-10331, (ii) already the validation set, (iii) 10332-10347, 10348-10349 spare; the
   confirmatory H01 partitions 10350-10357 are reserved from B2's block by this amendment (B2's range moves to 10358-10399 under its own
   amendment). Reserve for a repair re-run: 10600-10799 is NOT used by Part B; a repair re-run takes 10900-10949 (unallocated, grep
   before use under a dated line).
6. **The record (3.1, 3.2).** `tools/g4_partb_campaign.json`, one dict the rule reads (schema confirmed with G7): `source` "part_b",
   `frame` "tangential", `form`, kernel parameters `a`, `sigma_um`, `c`, `lambda_um` (the global set), `pathway_amplitudes` and (if P is
   kept) `pathway_widths`, `beta` (B2's, else 0 with `beta_fallback` true), `dbar` and its companions (N, E, reciprocal fraction,
   density disclosure; 2026-10-04 amendment), the H01 TANGENTIAL soma density per mm^2 of sheet (pooled and per layer; area = the
   (r dtheta) x z extent of the occupied sheet, method recorded), the frame-validity numbers, the T3 record's `cbd8ce14` and sha256s,
   the artifact sha256, harness sha256s and the git head. A consumer reading a field absent from the record refuses.
7. **Check list owed (red-first, each with a constructed red):** (a) the frame: a unit-trap (nm) and a theta-wrap mutant (dtheta
   not wrapped) each fail the planted recovery; (b) the pooling penalty: chosen on training folds only (a mutant that sees the
   held-out fold is caught by the disjointness assertion of 2.11 (d)); (c) the reading function's rows for RED-pool, RED-pathway-flat and
   REFUSED (frame invalid) each reached by a constructed input; (d) the record round-trips through `wiring_prior._check`.
8. **What a PASS licenses and does not:** the tangential kernel and pathway structure favoured over their distance-free twin and over
   one global width, on the c3 graph as released, at soma-distance grain; never a benefit to the engine, never a biological law, never
   the attachment rule's charge (T2 and Part D carry that). Reconstruction completeness (2.1) is not separated.

### Dated addendum 2026-10-07 to the Part B amendment -- what the instrument build fixed, before any Part B run (no edge read)

Instrument: `instruments/h01_partb_tangential.py` + `tests/test_h01_partb_tangential.py` (commit following `61ffd404`). Choices the amendment
left open or that the build forced; each is a named question for the panel, none was tuned on H01:
1. **P is a profile fit, not a joint refit.** P fits each cell's log-width offset delta_p on a grid (31 points on [-1.5, 1.5], offset
   scales sigma and lambda together) given the GLOBAL shape fitted on the same training set; amplitudes are profiled per cell. The
   penalty (1, 4, 16, 64 nats per unit delta^2) is chosen on the training folds only by nested folds that reuse the outer-training
   global shape (a one-parameter leak, disclosed).
2. **Amplitude pseudo-count 0.5** on every cell (F and G alike), so a cell with no training edge keeps a positive probability.
3. **Arms and contrasts.** G-F (kernel against its distance-free twin) and P-G (pooling against the global width), scored on neuron folds
   (decide), the z-interior and the four polar-angle region blocks (agree), with T3's tri-state and band machinery (`seed_state` logic
   reimplemented over the Part B contrasts; bands calibrated on planted-flat seeds, validated on an untouched flat set).
4. **Reading rows.** REFUSED_FRAME, REFUSED, RED_PATHWAY_FLAT (G-F not +1 on neuron folds), NOT_READ_BOUNDARY / NOT_READ_DISAGREE
   (opposite resolved states against the interior or the region aggregate), RED_POOL (P-G not +1: the global width alone is kept),
   PASS (pooled). The planted rows' expectations: flat validation RED_PATHWAY_FLAT; Gaussian 100 and exponential 100 RED_POOL with the
   width recovered within 10 percent on every seed and the matching single form beating the other on held-out LL (a single-width
   world has nothing for pooling to find, so RED_POOL is its correct reading); pathway widths PASS; the pathway-flat world RED_POOL.
   The amendment's list read "G/E recovered and selected" and "pathway widths recovered by P" without naming the verdicts; these are the
   verdicts that follow.
5. **Planted generator** is edge-level over every ordered pair (like T3's), with the amplitude scale solved exactly (linear) and refused
   if any pair clips at 1; pathway widths go to the two most populous cross-class cells; amplitudes are `CONN_PROB` for L2-L6 and 0.02 for L1 and
   white matter (a session choice).
6. **Synthetic positive control (built, run on a 240-unit two-class slab):** planted pathway widths 20 and 250 um over a 60 um base -> P-G
   +125 to +304 nats per seed; the same world without them -> P-G -8.5 to +5.2. Run first on a 7-band population the control did NOT fire
   (the two planted cells held about 1 percent of pairs each): that is a power limit of a tiny population, and the planted rows on H01
   (14,215 units) must show it fires there before any H01 edge distance is read.
7. **Not yet built:** the per-band tangential density and dbar on H01 are implemented (`tangential_density`, `dbar`) but the record writer
   (`tools/g4_partb_campaign.json`) and the CLI are not; the run waits for the lead's go and the panel.

### Dated addendum 2026-10-07 (b) to the Part B amendment -- the pooling-sighted gate, the record writer, the constructed reds (no edge read)

Pointers (no frozen passage is edited): adds to the addendum above, item 4 and item 7; lead's ruling 2026-10-07 on finding (1).
- **The gate (finding 1, an explicit reading row, not a caveat).** The planted `pathway_widths` row no longer expects PASS; it is the
  POOLING GATE: its neuron-fold P-G state on H01 positions must be +1 (P sees pathway widths on these positions). It is excluded
  from `all_rows_hold` and from `validate_planted`'s row checks (every other planted row still recomputes and must hold); its result is
  `pooling_sighted`, recomputed from the planted record at the H01 read. The reading gains the row NOT_READ_POOLING_UNSIGHTED, placed
  after REFUSED_FRAME, REFUSED, RED_PATHWAY_FLAT and the boundary and disagreement rows and BEFORE RED_POOL and PASS: an unsighted P
  makes no P-G reading interpretable, while the kernel-versus-flat reading (G-F) stays read. Constructed reds in the test file cover
  the row order, a record with the gate row unfired (the strict gate still validates it, the reading refuses P-G) and a record
  with a recovered width 25 percent off (the strict gate refuses it).
- **Writer and CLI.** `build_record` writes the schema agreed with G7 (source, frame, form, a = 1, c, sigma_um, lambda_um,
  pathway_amplitudes, pathway_widths when pooled with the chosen penalty, beta 0 with beta_fallback true until B2, dbar and its
  companions, the tangential density, the frame-violation number, the artifact sha256, the T3 record's committed-blob sha256); a test
  feeds it to `growth/wiring_prior.attach_probabilities`. `h01_partb_tangential planted|h01 --artifact ... --out ...` is the CLI
  (`h01` also takes `--planted` and `--t3`).
- **Constructed reds added:** the unit trap (positions in nm, refused by an extent check), the nested split's leak check (`inner_split`
  asserts, and a counts test shows nothing touching the outer or inner held-out fold is ever in train; `leak_free` rejects both
  leaky variants). The theta-wrap mutant is covered by the d_tan value test.
- **Not re-run after this addendum's code:** the two slow tests (the mini planted stage and the pooling positive control) were not
  re-run (the lead asked for no multi-minute tests while the battery runs); the 24 fast tests pass.

### Dated pre-data amendment 2026-10-07 (c) to the Part B amendment -- the panel's folds (Codex gpt-6.1-sol, prereg lens, clone c28c7d7b); no edge read

Pointers (no frozen passage is edited): where the amendment and the code disagreed the CODE was fixed to the frozen text; where the
text left a statistic or a rule open, the choice is registered here, panel-prompted, before any Part B run. The p8 and safety lenses
did not read the clone and are pending. Fold commits `f148b7a7`..the one after `105779d7`.
- **M1 (5% frame bar).** The bar is the SOMA-level fraction (amendment 1's words), no longer the cross-band pair fraction. Registered
  statistic: somata ordered by r descending; a soma violates when any of its 5 r-order neighbours on either side is out of order (an
  earlier neighbour with a deeper band, or a later one with a shallower band); the fraction and the count are recorded; the bar stays 5
  percent. W = 5 is a session choice, named for the panel.
- **M2 (form).** The exported kernel is the SELECTED form. Rule (T3's A2 shape): the better single kernel by summed neuron-fold held-out LL
  (tie order: Gaussian), upgraded to the mixture iff the mixture's advantage over it is a MET paired contrast over the 8 seeds above a
  band calibrated on the planted-flat seeds (`form_gap`, locked with the other bands). The record exports that form's parameters (an
  unused component weighted 0), `form_t3` and `form_disagrees_t3`; a disagreement with T3's K is routed to the owner (2.8), T3's
  verdict unchanged.
- **M3 (regions).** Every held-out region must read G-F +1: a new row RED_PATHWAY_FLAT_REGION (T3's A3 row 6 analogue), after the boundary and
  disagreement rows and before the pooling rows.
- **M4 (flat validation).** The validation row must read RED_PATHWAY_FLAT AND carry no G-F +1 under any scoring (neuron, interior,
  every region block, the region aggregate): A5's bar.
- **M5 (exposure validator).** It compares the whole plan (names, truths, seeds, expectations, order), not names only.
- **M6 (T3 reference and provenance).** `--t3` is validated: the artifact is the pinned one, the T3 reading is RED_EXP or a PASS with K
  not none, and the file carries its git head and harness hashes (A13); `score_h01` refuses without it, before reading any file. Every
  output serialises the git head and the LF-normalised hashes of the harness files.
- **M7 (regions' penalty).** Region blocks choose the penalty by the same nested training-only split as the neuron folds.
- **B1 (pathway recovery).** The pooling gate now requires, beside P-G +1 on the neuron folds, that P's fitted per-pathway widths recover
  both planted widths within 15 percent on EVERY seed (single-kernel Gaussian shape and per-cell offsets fitted on all pairs, the
  penalty the nested folds chose most often). A gate row unrecovered reads the same as unfired: P-G is NOT_READ.
- **m1 (seeds).** The synthetic tests now draw development seeds only (10020-10062); the earlier build and three scratch scripts drew
  campaign seeds 10316-10335, 10332-10335, 10340-10342, 10350-10351 and 10300-10315 on SYNTHETIC populations (no H01 edge, no H01
  position), disclosed; none of those draws is a reading, and the campaign's own draws on H01 positions are unaffected.

### Dated pre-data amendment 2026-10-07 (d) to the Part B amendment -- the p8 lens's folds (Codex gpt-6.1-sol, clone c28c7d7b); no edge read

Pointers (no frozen passage is edited); adds to (c). The p8 lens re-found B1, M1, M5 and M7 independently and added four:
- **B2 (delivered kernel = read kernel).** `growth/wiring_prior.py` now applies a pooled record's per-pathway widths: `pathway_cell(pre, post)`
  reproduces Part B's cell id (pre class x 14 + post class, class = band index x 2 + sign > 0) and `kernel_shape(record, cell)` returns the
  pathway's own widths when `keep` is "pooled" (int or string keys), the global ones otherwise. A global-keeping record ignores any
  stored widths. A test builds a pooled record from a planted pathway world and checks the consumer kernel against it.
- **N1 (amplitudes after the final offsets).** A pooled record's per-pathway amplitudes are profiled AFTER the fitted offsets, so they
  belong to the widths the record delivers (a test recomputes them).
- **N2 (inner validation).** The penalty search refits the global shape on EVERY inner training split (warm start from the outer shape,
  optimum decided by that split's counts); a spy test checks each fit sees exactly the inner-training counts and never the held-out edges.
  Cost rises (about one Nelder-Mead per inner split, 4 per outer fold); H01-scale runtime remains unmeasured.
- **N3 (zero exposure).** A cell with no exposure in the training counts takes the POOLED amplitude (pooled profile for G and P, the pooled
  rate for the flat twin) instead of the pseudo-count over a vanishing denominator; both arms treat it identically so no contrast is manufactured.

### Dated pre-data amendment 2026-10-07 (e) to the Part B amendment -- the safety lens's folds (Codex gpt-6.1-sol, clone c28c7d7b); no edge read

Pointers (no frozen passage is edited); adds to (c) and (d). The safety lens re-found B2, M5 and M6 and added six:
- **S1 (output paths; live-lake risk).** Both campaign CLIs (`h01_distance_kernel`, `h01_partb_tangential`) call `safe_output` BEFORE any
  computation: it refuses the live lake directory and any `brain_lake.bin`, any input (resolved path and samefile, so an alias is caught),
  anything that already exists and a missing parent; the write is `write_exclusive` (O_EXCL, never truncates). Constructed reds: the
  artifact, a hard-link or symlink alias of it, a path inside the live lake, a `brain_lake.bin` name, a missing directory, an existing
  output, a path that appears after the check (FileExistsError).
- **S2 (artifact swap).** `_verified` hashes ONE read of the file and loads those same bytes through BytesIO; a test swaps the file on disk
  right after the read and still gets the verified data. (A change to `h01_distance_kernel.py`, an instrument already read once; its
  behaviour is unchanged on an unswapped file.)
- **S3 (record identity).** A planted record carries its identity (frozen configuration, frame centre, planted-amplitude fingerprint, LF-
  normalised hashes of the instrument's source files) and `validate_planted` refuses a record whose identity differs or is missing: a
  changed PENALTIES, a moved centre, a changed source file, or a stripped identity each read as refused. The git head is recorded in the
  provenance, not compared (documentation commits move it without changing the instrument).
- **s1 (cost).** Each split's per-cell offset grid is computed once (`delta_table`) and every penalty picks from it (`pick_delta`); a spy
  test counts one table per inner split.
- **s2 (memory).** `score_h01` keeps only the first seed's pooled aggregates (n, k), not its histogram set.
- **s3 (self-check).** `h01_partb_tangential` with no arguments runs a synthetic self-check (frame, unit trap, histograms, a planted kernel
  beating its distance-free twin, reading rows, the exposure gate, the leak check; about 30 s) and is registered in `run_selfchecks.py`.
  Observed while building it (disclosed, not acted on): on a 120-unit population with 300 planted edges the kernel arm LOST to its
  distance-free twin by 173 nats held-out (196 per-cell amplitudes against 300 edges); at 240 units and 1,200 edges it wins by about 800.
  The instrument's small-sample behaviour is overfitting-limited, not blind; H01's 70,001 edges are the regime that matters, and the
  planted rows on H01 positions are what decides whether the arms are sighted there.

### Dated pre-data amendment 2026-10-07 (f) to the Part B amendment -- the fold-lens panel's round-2 folds (Codex gpt-6.1-sol, range c28c7d7b..48c6ea71); no edge read

Pointers (no frozen passage is edited); adds to (c)-(e) and supersedes (c)M2's wording where named. Panel-prompted, before any Part B run
and before any H01 edge or position read for Part B. LABEL: these folds were verified by their own constructed reds and the fast test suite
only; they were NOT re-panelled (a third panel round needs the owner). Each fold is one commit on `claude/g4`.
- **F1 (the exported kernel is the scored kernel; fold-lens BLOCKER).** G and P are the MIXTURE (frozen text 2: "form = T3's K, the mixture,
  refit tangentially"), and every verdict, penalty and sightedness reading is earned by those arms. (c)M2 exported the form `select_form`
  preferred, which the PASS never tested. Superseded: the record exports `SCORED_KIND` = the mixture (`form`); `select_form` is DISCLOSURE only
  and its result is recorded as `form_selected`, with `form_disagrees_t3` = (T3's K differs from the tangentially selected form), routed to
  the owner as 2.8 requires. T3's verdict does not change. Constructed red: a unit set whose selection is Gaussian while the verdict is PASS
  exported Gaussian on `48c6ea71`.
- **F2 (B1's recovery check measures the deciding estimator; fold-lens MAJOR).** (c)B1 left the estimator of the pathway-width recovery check
  open and the build used a separate Gaussian-only fit, which could recover the planted widths while the mixture P that scored P-G and is
  exported did not. Registered: the check fits the MIXTURE (`SCORED_KIND`) on all pairs with the nested folds' modal penalty and reads a
  pathway's width as sigma x exp(delta) -- the record's own `pathway_widths`. The 15 percent tolerance is unchanged. Measured on a
  synthetic two-class slab (development seeds, planted 60 / 160 um, 1,500 edges): seed 10052 the Gaussian fit read 62.2 / 138.5 while the
  mixture read 44.0 / 132.1 (P-G +70.4); seed 10051 the mixture read 53.9 / 295.2. A gate row the mixture does not recover therefore reads
  NOT_READ_POOLING_UNSIGHTED: that is the honest reading, not a defect to tune away, and may be the outcome on H01.
- **F6 (B1's recovery is derived from the authorised truth; fold-lens MAJOR).** `pathway_recovered` zipped the record's own `fitted` against
  its own `planted`, so an empty `planted`, or cells and widths that were wrong but self-consistent, passed. Fixed to (c)B1's words: the
  expected cells and widths are derived from the registered truth and the H01 positions (`pathway_expected`; the two most populous
  cross-class cells at 60 and 160 um); a record must carry exactly those two cells with two finite fits within 15 percent on every seed.
  `recovered`, `_holds`, `pooling_sighted` and `validate_planted` take the population. Red on `32b8a615`: `planted = []` with fits 75 / 190,
  and a self-consistent wrong-cell record, both returned True.
- **F5 (the inner fit takes no outer initialiser; fold-lens MAJOR).** (d)N2 said the penalty search refits the shape on every inner training
  split "optimum decided by that split's counts", but the refit was warm-started from the OUTER fit, which saw the inner-held-out edges; when
  the inner objective is flat (one occupied bin with n = k, clipped) the Nelder-Mead start IS the answer (init 1 um returned log-widths
  [0, 0], init 100 um [4.6, 4.6]). Fixed to N2's words: each inner fit starts from its own training counts (the grid start), `fit_global`
  loses its `init` argument and `choose_penalty` its outer-shape argument. Cost: one grid scan per inner split (the fast test file
  went from about 53 s to 65 s); the H01-scale cost is unmeasured and waits for the machine. Red on `d6358c24`: the spy saw a non-None
  initialiser on every inner fit.
- **F4 (the form band is calibrated on the contrast selection makes; fold-lens MAJOR).** (c)M2's `form_gap` was calibrated as the mixture over the
  BETTER single form per unit, while selection tests the mixture against the single form chosen by the summed scores. Registered:
  two bands, `form_gap_gauss` and `form_gap_exp` (max |mixture - that form| over the calibration units), and selection uses the band of the
  form it chose. Since F1 the selection is disclosure only, so this governs `form_selected` and `form_disagrees_t3`, not what is delivered.
  Red on `aaa34e12`: calibration units alternating Gaussian 100 / exponential 100 with the mixture at 101 gave band 1, and selection
  (gaps 1 / 101, mean 51, t about 2.70) upgraded to the mixture.
- **F3 (whole-band order; fold-lens MAJOR).** (c)M1's soma statistic (W = 5) cannot see a wholly inverted frame with few band boundaries: bands
  `[2]*333 + [1]*333 + [0]*334` from the outside in mark 20 / 1,000 somata (2 percent) and pass the 5 percent bar. Registered, additive,
  before any Part B run: a second pre-data refusal, REFUSED_FRAME when the median r of an occupied band RISES with the band index (band 0
  outermost; ties allowed). It is a refusal only, never a recorded statistic. NEVER EVALUATED ON H01 POSITIONS: per the lead's ruling the
  rule was not fitted to, or checked against, the 14,215 H01 somata; if it fires there the reading is REFUSED_FRAME and the owner is told,
  not the rule retuned. Constructed red on `1f13ef06`: the inverted frame above passed the frame gate and `score_h01` proceeded to read.
- **F7 (the T3 reference is the committed blob; fold-lens MAJOR).** (c)M6 checked the T3 file's fields but not that it IS the record the frozen text
  names, and `score_h01` accepted any truthy `t3_ref`. A JSON carrying the pinned artifact sha, an accepted verdict and K, `git_head = "fake"`
  and a dummy harness mapping passed. Now `check_t3_record` also requires the file's LF-normalised bytes to equal the blob committed at
  `cbd8ce14` (`tools/g4_t3_campaign.json`, the commit the frozen text names): an untracked, edited or other file is refused, identical
  bytes anywhere are accepted. `score_h01` calls `verify_t3_ref`, which requires that blob hash, a READ verdict and a kernel in the reference.
  The record also names the commit (`commit`). Integration note for the lead: the check reads `git show cbd8ce14:...`, so that commit must stay
  reachable on the integration head. Red on `9404c930`: the fake-field file returned a reference with K "mix".
- **F8 (identity is captured before the draws; fold-lens MAJOR).** (e)S3 stamped the planted record with `identity()` AFTER the campaign, so results
  drawn under source A could leave stamped with B's hashes if the file changed mid-run. Now `run_planted` and `score_h01` capture the identity
  before any draw, stamp the START identity, and refuse (`ExposureRefused`, "changed during the campaign") if it differs at the end.
  Red on `0189433b`: a source flip during the draws was stamped and returned.
- **F9 (a pooled record must carry its widths; fold-lens MAJOR).** (d)B2's `kernel_shape(record, cell)` answered a pooled record with no
  `pathway_widths` field by silently serving the global kernel, against the frozen rule that a consumer reading a field absent from the record
  refuses (item 6). Now a pooled record without the mapping raises `RecordRefused`; an empty mapping (every offset zero) and a pathway absent
  from a present mapping keep the global width as before. Red on `5c6ecba2`: `keep = "pooled"` with no widths returned the global probability.
- **F10 (one seed's histograms at a time; fold-lens MINOR).** (e)s2 kept only the first seed's aggregates, but the loop still held the previous
  seed's histogram set while the next was allocated (two sets at once, about 1.66 GB at the archived 4,000-bin size). The per-seed loop is now
  `_score_seeds`, which frees each set after scoring. Red on the extraction alone: the previous set was alive at the next build
  (alive counts `[0, 1, 1]`, now `[0, 0, 0]`).
- **Record 2026-10-07 (f) slot 2 -- slow tests and F5 cost; no edge read.** `test_planted_stage_holds_and_the_gate_recomputes_it` (613 s) and `test_pooling_positive_control_and_its_null` (23 s) pass at `0f5d4681`, RC 0, live lake unchanged. F5 cost, a SYNTHETIC BOUND ONLY (H01 unmeasured; the F5 increment is not isolated, the pre-F5 version was not timed): one outer fold of `choose_penalty` on random counts took 2.3 s at nb 300 and 38.3 s at nb 4000, about 70 min of penalty search per H01 read at nb 4000 single-threaded (14 calls x 8 seeds, an extrapolation).

### Dated pre-data note 2026-10-08 (g) -- the harness changed: Part B units run in threads; no edge read, no frozen passage edited

Why: the Part B planted stage is 48 units and the H01 read 8, each unit about 14 `choose_penalty` calls (amendment (f) slot 2: 38.3 s per outer fold at nb 4000, synthetic bound), in ONE thread: about 7-8 h plus about 70-80 min (projection, Part B never timed on H01), against T3's 2995.7 s and 103.0 s. A repair re-run (A6) would cost the same again. The units are independent (each seed spawns its own streams, A9; the population is read-only) and the fits are pure-Python Nelder-Mead (no scipy), so on the free-threaded 3.14t build they parallelise.
What changed (instruments/h01_partb_tangential.py, one commit): `run_planted(..., workers=1)`, `score_h01(..., workers=1)` and the CLIs' `--workers N` map each row's units (and the H01 read's 8 seeds) through `_fan`, a `ThreadPoolExecutor.map` that returns results in input order; `workers=1` is the previous serial code path; `workers < 1` raises. `build_hists` is wrapped in a lock (`_build`): the histogram build's chunk working set is the transient memory peak, so builds are serialised and a unit holds its finished set (about 0.83 GB at nb 4000, amendment (f) F10) only while it is scored.
Unchanged by construction: every statistic, band, row, seed, identity field and gate. The S3 identity is still captured before the first draw and compared at the end (F8) in the parent; `workers` is NOT part of the identity or of the record, because a threaded run must equal the serial one.
RAM bound (projection, nb 4000): peak about workers x 0.83 GB + one build transient (about 1 GB, the T3 chunk figure) + the interpreter; workers = 4 about 4.5 GB, workers = 3 about 3.6 GB. The caller chooses `--workers` against the free memory at launch.
Constructed reds (tests/test_h01_partb_tangential.py): the threaded planted stage serialises byte-equal to the serial one on a small plan (6 units, 3 threads); a source change during a threaded campaign is still refused (F8); builds never overlap (peak 1) and `workers = 0` raises.
Label: this harness change is verified by those tests and the fast suite only; it was not panelled.

---

## DATED PRE-DATA AMENDMENT -- Part B2 (3.1b), committed by the lead 2026-10-10 under board ruling 26 (additive, zero-removed-lines) and ruling 22 (option B). Pre-data: no Part B2 number exists; seeds 10350-10399 unspent; beta = 0.0 with beta_fallback true in the module; tools/g4_partb_campaign.json absent. Body as drafted by the row and verified additive-only by the lead.
# DRAFT (NOT COMMITTED) -- Part B2 (3.1b) dated pre-data amendment: the region blocks are ruling 22's polar-angle quartiles

**Status: DRAFT ONLY, written by G4 (recovery worker) for the LEAD to commit.** No frozen passage is edited by this
file; nothing here has been run, measured or read. Date: 2026-10-09 (pre-data); the lead sets the committed date.
Target location when committed: `specs/022-unified-brain-arc/evidence/g4-wiring-prior.md`, as a new dated amendment
after the 2026-10-06 (2.15) amendment and before Part B2's first run.

## 1. Why it is owed

- Section 3's intro: every part "owes a dated pre-registration amendment before its first run"; 2.14 A13 names the
  Part B2 amendment explicitly -- "The Part B2 amendment freezes the rest before its first run."
- Part B2 is unbuilt and unrun: `instruments/h01_partb_tangential.py` records `beta = 0.0` with `beta_fallback`
  true and its docstring states "beta = 0 until B2"; `tools/g4_partb_campaign.json` is absent from the tree
  (`git ls-tree -r --name-only HEAD` lists no such file), so no Part B2 number exists and the seeds 10350-10399 are
  unspent.
- 3.1b names no second instrument. Its hold-out is 2.14 A12's 5-fold split over ELIGIBLE PAIRS. Part B (3.1, the
  Part B amendment item 2) is scored "per 2.4-2.5 (neuron folds decide, polar-angle region blocks agree)". Left
  implicit, a Part B2 run could carry an agreement reading on any split, or none.

## 2. Ruling 22 (board DEPENDENCIES.md), verbatim

> 22. G4 check (j): option (B) as a DATED PRE-DATA AMENDMENT -- region blocks = quartiles of the polar angle about
> the white-matter circle's centre (462.3, 2806.0) um, disclosed as chosen after positions-only tables of three
> centres (one passed; its thin L1 cell 13 stated); the planted stage tests it before any edge is read. The dev
> rehearsal on 10060-10099 (positions + degree marginals, one process, nothing to tools/) is approved now.

## 3. The definition (nothing new; it re-points at the 2026-10-04 amendment)

Part B2's region blocks are the four quartiles of each soma's polar angle about the white-matter circle's centre,
(462.3, 2806.0) um: `theta = atan2(y - cy, x - cx)` in the x-y plane, z ignored. The centre is read from the code
constant `placement.LAYER_CIRCLES["value"][0]` (never typed) and is the same centre the T3/Part B region blocks and
Part B's tangential frame use. It is implemented once in `instruments/h01_distance_kernel.py::region_blocks`
(`N_BLOCKS = 4`, the 2026-10-04 amendment, lead ruling 22 option B) and reused unchanged by Part B through
`t3.region_blocks(pop.xyz)`; Part B2 reuses it the same way. No second implementation, no retyped centre, no
re-derived split. This replaces 2.4's second bullet's x quartiles for Part B2 exactly as the 2026-10-04 amendment
already replaced it for T3 and Part B; it introduces no new definition and reads no edge.

## 4. Where the blocks enter Part B2 -- and where they do not

- **The deciding hold-out is unchanged.** Beta is fitted and decided under A12's contract: every ordered pair
  (connected or not) assigned to one of 5 folds by the pair-partition stream (A9 stream 2) of seed s; test = fold f,
  train = every pair outside f; covariates `out_i`, `in_j` and `m_ij` computed from the TRAINING GRAPH only; thinning
  disclosed (training graph ~4/5 of edges, covariates not rescaled, beta reported as fitted on the thinned graph).
- **The region blocks are the agreement instrument, not a third hold-out.** The pair-fold fit decides. The four
  region blocks carry per-block and aggregate readings of the same contrast for disclosure: a region block whose
  state disagrees with the pair-fold decision is reported as a disagreement (2.8 routing), never averaged away and
  never silently passing. The instrument's states follow 2.5/A2: one deterministic `d_r` per block, state +1 if
  `d_r > B_r`, -1 if `d_r < -B_r`, else 0; the aggregate is `sum_r d_r` against the sum of the blocks' bands;
  `T_BAR = 1.895` where the reading is t-based.
- **A7 binds these blocks exactly as the old ones.** Every block spans every (laminar) layer; the per-block per-band
  unit-count table (L1..L6, white matter) is recorded before any edge is read; a block with an empty band REFUSES the
  region instrument and the reading takes NOT READ (region instrument invalid, A3 row 2) rather than substituting
  another split. Check 2.11 (j) is re-run on these blocks and its table is recorded.
- **The null bands are calibrated per scoring, per contrast, per block** on planted-flat seeds (2.5), so the region
  reading of the beta contrast keeps its own positive and false-positive controls.

## 5. Disclosures carried (positions only; no edge has been read)

- Three distinct circle centres were tabled on positions only. Only the white-matter centre passes (j); the other
  two, (1149.9, 2458.4) and (1158.2, 2411.7), leave block 0 without L1 (minimum cell 0) and would have made the
  region instrument invalid.
- The thin cell is stated: block 0's L1 = 13 units, so block 0's held-out set carries few pairs. Per-block counts
  (L1..L6, white matter): [13, 719, 738, 737, 572, 516, 259] / [190, 1332, 714, 543, 467, 216, 91] /
  [208, 1289, 705, 592, 483, 184, 93] / [116, 1369, 789, 637, 493, 124, 26].
- The single-centre approximation stays disclosed beside Part B's frame-validity check (`layer_of` monotone in the
  radial coordinate r on the 14,215 somata; the violation count and the neighbour-disagreement fraction recorded; a
  violation fraction above 5% reads REFUSED, frame invalid, and Part B takes no edge read).

## 6. What this amendment does NOT change

A12's hold-out contract; the degree-corrected model `p_ij proportional to out_i x in_j x g(d_ij) x (1 + beta m_ij)`;
the planted controls first (a kernel-only world must read beta not above its null -- the confound control, since
distance and degree alone create shared partners -- and a planted beta > 0 world must recover beta; either failing
reads REFUSED and T4 runs at beta = 0 with the shared-partner clause reported untested, G7's fallback); the seeds
10350-10399; the ban on fitting beta on modularity; Part B's own reading and record.

## 7. What tests it before any edge is read

The planted stage (2.14 A5-A6; 2.15's `validate_planted`, recomputed from the record) runs Part B2's controls
through the same split: the region instrument's positive controls (a planted kernel must read +1 on every block,
A3 row 6) and its false-positive control (flat validation binds the new split exactly as it bound the old one).
Check (j) is re-run on these blocks and its table recorded in the campaign record. The amendment itself carries no
deciding number.

## 8. What Part B2's record section carries

In `tools/g4_partb_campaign.json` (one dict, schema confirmed with G7; a consumer reading a field absent from the
record refuses): the fields the 2026-10-04 amendment froze for Part B (`source` "part_b", `frame` "tangential", `form`
and the kernel parameters, `pathway_amplitudes`, `pathway_widths` if P is kept, `dbar` and companions, the tangential
density disclosures, the frame-validity numbers, the T3 reference `cbd8ce14` and sha256s, the artifact sha256, the
harness sha256s and the git head) plus, for B2: `beta`, `beta_fallback`, `centre_um` = [462.3, 2806.0], `blocks` (the
per-block per-band unit-count table), `check_j` (its table and pass/fail), `region_blocks` (per-block states),
`region_aggregate`, `region_valid` and `bands_sha256`.

## 9. Note for the lead

This draft is the only artifact changed; it lives in the run directory
(`sndl-runs/2026-10-09-step5/rows/g4-b2-amendment-draft.md`), not in the worktree, and is NOT committed. Per ruling
26 / the brief, dated pre-data amendments are committed by the lead. G4 has not touched the frozen evidence file.


## DATED SUPERSEDING NOTE 2026-10-10 (lead; additive; supersedes the draft scaffolding above)

The block above is the Part B2 (3.1b) dated pre-data amendment, and it **IS committed** -- by the lead on
2026-10-10 under board ruling 26 (purely additive, zero removed lines, the original an exact byte prefix),
carried onto `claude/int3` as pick `26f40802`. Three statements printed above are therefore **superseded**:

1. The heading `# DRAFT (NOT COMMITTED) -- Part B2 (3.1b) ...` and the line
   `**Status: DRAFT ONLY, written by G4 (recovery worker) for the LEAD to commit.**` -- the amendment was
   committed. Cause: the lead's commit stripped the draft's front matter only as far as the first `###`,
   leaving this heading and its status line behind.
2. This section 9's "it lives in the run directory ... and is NOT committed" -- superseded for the same
   reason; the run-directory draft is retained as its provenance, not as its location.
3. The cross-reference at line ~983, "reported as a disagreement (**2.8 routing**), never averaged away".
   Section 2.8 is "The kernel adopted, and its width" and contains **no** disagreement routing. The routing
   this amendment defines is its OWN section 4: the region blocks are the agreement instrument, the A12
   pair-fold fit decides, and a block that disagrees is reported, never averaged, never a veto. Read
   "(2.8 routing)" as "(this amendment's section 4)".

Corrected byte figures for the additive claim, re-measured as raw bytes on both trees (an earlier lead post
said 106580; that was a character count, not a byte count): parent blob 98387 B, commit blob **106579 B**,
exact byte prefix, 0 CRLF, +104 lines / +8192 B. The `claude/int3` pick `26f40802` carries two blobs
byte-identical to `claude/g4-b3` `68848e11`'s.

No definition, statistic, band, row, seed, identity field or gate changes by this note.
