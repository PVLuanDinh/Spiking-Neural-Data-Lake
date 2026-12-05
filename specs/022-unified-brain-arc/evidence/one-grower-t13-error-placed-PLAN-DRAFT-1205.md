# One-grower T13: an error-directed candidate draw. PRE-DATA PLAN, r2 FROZEN 2026-12-05 19:30Z

Status: FROZEN. Reviewers A and B confirmed r2 and its folds (19:09Z, 19:28Z; r1 at 828ea7d3 was
challenged by both and is replaced). The file keeps its DRAFT name so earlier references resolve.
FREEZE LINE, 2026-12-05 19:30Z: the text below is in force as written at this commit; no seed had run
when it was frozen. Board: SEEDS.md at 94 lines, sha256
7b542021eedd127b10e6a12df584e4cd978e183e4153be8b30f6ec1121ec52a2; L91 dev 9752-9759, L92 confirmatory
9720-9743, L93 reserve 9744-9751; no collision (SHOWCASE-EXP's largest used seed is 9711). Named risk:
SHOWCASE's same64/run_shuf.py accepts any --seed, so a future S64-SHUF run at s >= 20 would reach 9720.
What may run now: the dev block 9752-9759 only, in the cloud. The confirmatory block waits for the dated
VALUES LINE of section 6 (every fixed value, the width, `a`, R's dev mean, the 10% in units beside the
block size, the SD bound, N) and the reviewers' read of it. Any change to this text is a dated amendment
below it, written before the data it applies to.
What this is and is not (A and B): T13 here is an ERROR-DIRECTED DRAW. It does NOT discharge the design
row's "placement's first consumer": no map position is read, so the provisional map positions keep their
no-consumer mark and their dated expiry. The map reading stays owed after G4 Part B records a density.
Source row: `docs/handoff/ONE-GROWER-DESIGN-1016.md` T13 ("Error-placed growth (GNG accumulator, G2 rank 1)
as placement's first consumer; red: error confined to one planted cell, error-placed must solve with fewer
units than random; control: random placement at equal budget; a null removes the port, P8 clause 5").

## 0. Scale line (P8 amendment, filled at disposition)

`NULL-RECORD:` units acted on = units grown per run (reported per arm); ticks = not a tick-driven run (one
fit per seed; rows per fit in section 3); seeds = N of section 6; mde = from the confirmatory block's own
paired SD (one-sided .05, power .8); re-test state = none.
Scaling axis named by the author with reviewer A: INPUT WIDTH, units following. The 10x re-test is the same
test at 10 times the input width, the same `a`, the same bars and controls.

## 1. What is measured today (code reading, no run)

- The percept grower (`NGSNN.fit`, through `candidate_lifecycle.draw_and_score`) draws every candidate
  unit's input weights UNIFORMLY at random (`(rand(P, d) * 2 - 1) * Lam` per scale) and keeps the ones that
  reduce the residual most (Eq. 6). Selection reads the error; the DRAW does not. As the input gets wide
  and the remaining error sits in a small part of input space, a uniform draw rarely lands a candidate
  there, and the block is spent on what was drawn.
- Placement labels are provenance only: s1 measured placement as a null with no consumer
  (`s1-placement-null.md`); map positions are the provisional G7 D6 fixture until G4 Part B records a
  density (T2+T3 record r3 section 6).

## 2. The mechanism under test (one, stated before any data)

An error accumulator over the units that exist, in the Growing Neural Gas sense, used only for the DRAW:
1. After each block's solve, every fitted scoring row's residual energy is credited to its winner: the
   existing unit with the largest response on that row (rows on which no unit responds go to one
   "unclaimed" bin). This reads the response matrix the fit already holds; no extra pass.
2. A CELL is an input-space cell: the rows one unit wins (or the unclaimed bin). The cell with the largest
   accumulated error is the parent cell.
3. Anchor rows are sampled from the parent cell with probability proportional to their residual energy.
   Each candidate keeps the incumbent's own uniform draw `u` and is moved toward its anchor:
   `W = Lam * (a * unit(x_anchor - mean) + (1 - a) * u / Lam)`, bias as the incumbent draws it.
4. Generator use (B): the uniform draw `u` comes from the model's own generator exactly as today (same
   order, same count) in EVERY arm; anchor sampling has its OWN stream, keyed by a string (arm name, seed,
   block index). A red checks that `u` is identical across all arms on one seed.
5. `a` is ONE constant for every anchored arm (E, S, G, O, S-cell) and for the 10x re-test, chosen on the
   dev block from {0.25, 0.5, 0.75} by E's units at the solve alone, frozen by a dated line.
6. Scoring, the acceptance bar, the block size, the stop rule and the readout solve are the incumbent's,
   untouched. The parent id is recorded in the BENCHMARK's rows only; no birth-label field is added (A).

What it is not: no new learning rule, no change to selection or pruning, no map-position change.

P2 line (B): the taught path's `targeted_source` TRAINS a candidate against the current residual; this
moves where an UNTRAINED candidate is drawn, for the percept grower. They are two proposers of
residual-directed candidates. If T13 is MET, they are not both left live: the next plan compares them
through the one candidate lifecycle (`candidate_lifecycle`) and adopts the better or merges them.

## 3. Fixture: the error confined to one planted cell

Generated, no real data. The input width is the LIVE percept width as the brain builds it at the freeze
(read from the code and entered in the freeze line; not a tuned value). K well-separated clusters. In
K - 1 clusters the label is the cluster id. In ONE planted cluster the label is decided by a fine
structure inside the cluster (sub-clusters small against the cluster spacing), so after the easy units
are in, the remaining residual sits in that one cell. The unplanted twin spreads the same amount of fine
structure evenly over all K clusters. Scales, candidates per scale, block size and stop rule are the
engine's current defaults.
A solve is the fit's own stop: train RMSE below `eps_tol` with held-out accuracy at or above the bar. A
run that reaches the row cap unsolved is CENSORED and is scored as worse than any solve: cap plus one
block of units.
What the dev block may fix, and from what (B, A): K, rows per fit, the fine-structure scale and the
accuracy bar are fixed from arms R and O ONLY (R solves with little censoring; O beats R). E, S, G and
S-cell are not looked at for them. Only `a` is chosen with E in view (section 2 point 5). A log of every
fixture value tried on the dev block is kept with the evidence.

## 4. Arms (each seed runs every arm on the same data, the same `u`, the same budget)

- R, random placement: the incumbent uniform draw. The comparator.
- E, error-placed: section 2.
- S (bar), fully error-blind anchoring: a cell chosen uniformly at random, rows sampled UNIFORMLY in it.
- G (bar), residual-weighted anchoring: anchors sampled from ALL fitted rows in proportion to their
  current residual; no accumulator, no cells. The cheaper form of the same idea.
- S-cell (report only): a random cell with residual-weighted rows (r1's S). It binds nothing; read with G
  it shows whether a gain comes from the cell choice or from the row weighting.
- O, oracle (harness positive control): anchors from the planted cell by construction.
Equal budget: the same candidates per scale per block, the same scales, block size and row cap.
Losing positions, recorded: B's "no extra arm"; A's r1 S as the attribution bar.

## 5. Endpoint, bars, readings

Endpoint: units at the solve (censored = cap plus one block), paired per seed. Every "X beats Y" below is
the same test: the one-sided 95% lower bound of the mean paired difference units(Y) - units(X) above 0.
A paired sign test is reported beside every mean.
- Harness: O beats R. If not, the fixture is blind and every reading is REFUSED.
- MET for the accumulator needs ALL of: E beats R; E beats S; E beats G, each on its own test at .05;
  E's held-out accuracy not below R's by more than 0.02 (lower bound of the paired difference; the dev
  block's paired accuracy spread is reported with the freeze); E censored on no more seeds than R.
  A tie between E and G goes to the cheaper form, G.
- G's own reading, written now: if E does not beat G, and G beats both R and S on the same block, the
  finding is "residual-weighted anchoring helps": G becomes the candidate for the engine comparison and
  the accumulator is not built.
- The reading between (A): E beats R but does not beat S, and G's own reading does not apply = "anchoring
  on data helps; error information not shown". Neither the accumulator nor G is built on it.
- Reachable RED (P8 item 1): on the unplanted twin the E-beats-R test must read NOT MET. If it reads MET
  there, a planted-fixture gain is reported as "anchoring helps", never as "error placement helps".
- What a MET may be called (A): "the mechanism works where the error is confined by construction". It is
  a positive control for the mechanism, not a capability result. E's share of O's gain is reported.
- NULL: E does not beat R, with mde at or below the smallest effect of section 6. mde above it:
  INCONCLUSIVE, not a null (P8 amendment item 4). The mde of a NULL or INCONCLUSIVE reading uses the
  P8 figure, power .8 (one-sided .05); the .93 of section 6 is only for sizing the three-bar MET.
- HARM: R beats E by the same test, or E's accuracy below R's past 0.02.
- If more than a quarter of the seeds are censored in R, the block is UNREAD and the fixture goes back to
  the reviewers. Censored runs are never dropped and never replaced.
Reported beside every reading: units and accuracy per arm per seed, candidates drawn, censored counts,
how often the parent cell was the planted one (E) and the unclaimed bin.

## 6. Seeds (board lines entered by the coordinator, PENDING-REVIEW; none runs before the freeze)

The 19:09Z hold (range of s in SHOWCASE-EXP's 9700 + s) is lifted: the board found no collision (freeze
line above). Board lines:
- L91, dev block 9752-9759 (moved from r1's 9700-9707: SHOWCASE-EXP uses label-shuffle seeds 9700 + s).
  Sizing and the fixed values of section 3 only. Nothing from it is ever a reading.
- L92, confirmatory block 9720-9743 (24 seeds). L93, reserve 9744-9751.
- The benchmark refuses a seed outside its registered family; registering 9720-9759 is a dated widening
  line written with the build, before any run.
- Smallest effect, FIXED NOW (A): 10% of R's mean units at the solve, R's mean measured on the dev block
  from R alone. N is sized on that, not on the dev effect of E. The freeze line states that 10% in units
  beside the block size; if it is under one block the line says so (the sizing may then pass 32 and
  come back to the reviewers).
- SD used for sizing (B): the upper 80% bound of the dev block's paired SD, i.e. the point SD x 1.353 at
  8 seeds, written in the sizing line.
- Cost in power of three bars (B): MET needs three tests at once, so each is sized at power .93 (one-sided
  .05) for the smallest effect, which keeps the conjunction at about .8 if the three were independent
  (they share E, so this is the cautious side). If that N is above 32, the plan returns to the reviewers
  before any confirmatory seed. Reserve seeds only complete the sized N, in order, never replace a seed.
- Order: dev block; a dated VALUES LINE here with every fixed value, the width, `a`, R's dev mean, N;
  the reviewers' read; then the confirmatory block in one launch. No look before all sized seeds ran.

## 7. Dispositions

- MET (for E, or for G under its own reading): credited at its measured scale only. It adopts NOTHING on
  the live path by itself. The next steps are separate and named: an engine-level A/B on the journaled percept stream on
  Luan's machine with the fingerprints, then the first live restart on it as Luan's own yes.
- NULL (P8 as POLICIES words it): the code stays off every live path under a `dormancy_gate.EXEMPT` row
  of disposition `scale-retest` naming this file's NULL-RECORD; no deletion before ONE re-test at 10x on
  the input-width axis (section 0), unless the result is a measured harm past the bar above or a structural null (stated
  with its argument and the argument's own check). A second null at 10x removes it (P8 item 5).
- HARM: deleted without a re-test, recorded.
- INCONCLUSIVE: no deletion and no credit; one sized re-run is owed.

## 8. Build scope, once this text is confirmed (not before)

- Opt-in only: a keyword on the benchmark's own fit call selects an anchored draw (a sibling of
  `candidate_lifecycle.draw_and_score`). The default path is byte-identical: same generator consumption,
  same rows, the existing fingerprint pins unchanged; a red compares a default fit before and after.
- The benchmark is an instrument at the FIT level (accepted by both reviewers): fixture, six arms, the
  readings. The grower and the engine do not call the anchored draw. The opt-in code carries a dated
  benchmark exemption in the dormancy table (B), with its expiry. Nothing runs on, reads or writes the
  live home; no brain.py edit.
- Reds, own commit: default-path identity; `u` identical across arms; O beats R on a tiny planted case;
  S samples uniformly (no residual read); G reads no cell; the accumulator credits every fitted row
  exactly once; a censored run scores cap plus one block; the reading refuses a block with a seed missing.
- Runs in the cloud on fixtures; no heavy run, no machine-pinned value.

## 9. Settled with the reviewers (r1's open points)

"Cell" = input-space cell (both); the map reading waits for G4 Part B. Controls as in section 4 (settled
18:56Z). The 0.02 accuracy margin is accepted. One `a` from the three stated values, the same in every
anchored arm and in the 10x re-test. Fit level accepted.

## 9a. Named dependency, dated 2026-12-05 (reviewers C and D, relay 19:26Z; logged only)

The T131 readout-encoding contest (PR 46 at aa4640af) found that event-code readers solve problems today's
reader does not (i.S0C1 10 of 10 against 0 of 10), so part of a diagnosed "capacity deficit" may be the
old reader. This benchmark runs at the fit level on the percept grower's own readout solve and does not
go through the posed reader, so its readings do not wait on that row. The dependency is on what follows a
MET: the engine-level comparison named in section 7, and any claim that a grown unit was NEEDED, must be
run under whichever reader is adopted, with the eligibility screen rerun under it, or the draw may be
credited for the reader's gain. Nothing is adopted today.

## 10. Pre-mortem (how this could mislead)

- The fixture could favour anchoring by construction. Guard: the unplanted twin and arm S.
- Selection already reads the error, so the draw may add nothing at this width: then the honest result is
  a null at this scale, and the units axis re-test is where a wide-input effect would show.
- An anchored draw could overfit the fitted rows. Guard: the held-out accuracy bound in MET.
- Dev choices could leak into the claim. Guard: disjoint dev and confirmatory seeds, a dated freeze line.
