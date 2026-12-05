# One-grower T13: growth placed where the error is. PRE-DATA PLAN, DRAFT r1 (2026-12-05)

Status: DRAFT for reviewers A and B. NOT in force. Nothing is built and no seed has been run. No seed runs
until (1) both reviewers confirm this text, (2) the coordinator sends a board claim line for the seeds in
section 6, and (3) this file is re-dated as frozen with those lines entered.
Source row: `docs/handoff/ONE-GROWER-DESIGN-1016.md` T13 ("Error-placed growth (GNG accumulator, G2 rank 1)
as placement's first consumer; red: error confined to one planted cell, error-placed must solve with fewer
units than random; control: random placement at equal budget; a null removes the port, P8 clause 5").

## 0. Scale line (P8 amendment, filled at disposition)

`NULL-RECORD:` units acted on = units grown per run on the planted problem (reported per arm); ticks = not
a tick-driven run (one fit per seed; rows per fit stated in section 3); seeds = N from section 6; mde =
computed from the confirmatory block's own paired SD (one-sided .05, power .8); re-test state = none.
Scaling axis named by the author: UNITS (a capacity mechanism): the 10x re-test is the same test on a
planted problem needing at least 10 times the units of this one.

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
2. The cell with the largest accumulated error is the parent cell (a unit's rows, or the unclaimed bin).
3. Anchor rows are sampled from the parent cell with probability proportional to their residual energy.
   Each candidate keeps the incumbent's own uniform draw `u` (same generator, same order, same count) and
   is moved toward its anchor: `W = Lam * (a * unit(x_anchor - mean) + (1 - a) * u / Lam)`, bias as the
   incumbent draws it. `a` is ONE constant, fixed on the dev block (section 6) from {0.25, 0.5, 0.75} and
   frozen by a dated line before any confirmatory seed.
4. Scoring, the acceptance bar, the block size, the stop rule and the readout solve are the incumbent's,
   untouched. An admitted unit's birth label records its parent unit id (or "unclaimed").

What it is not: no new learning rule, no change to selection, no change to which units are pruned, no
map-position change.

## 3. Fixture: the error confined to one planted cell

Generated, no real data. d-dimensional inputs in K well-separated clusters. In K - 1 clusters the label
is the cluster id (solved by a few units of any direction). In ONE planted cluster the label is decided
by a fine structure inside the cluster (sub-clusters at a scale small against the cluster spacing), so
after the easy units are in, all remaining residual sits in that one cell. The twin with no planted cell
spreads the same amount of fine structure evenly over all K clusters. Rows per fit, d, K, the scales and
the candidate count per scale are the engine's current defaults where one exists; every other value is
fixed on the dev block and entered here before the confirmatory block. A solve is the fit's own stop:
train RMSE below `eps_tol` with held-out accuracy at or above the bar fixed on the dev block; a run that
reaches the row cap unsolved is CENSORED at the cap and reported as such.

## 4. Arms (each seed runs every arm on the same data, same generator seed, same budget)

- R, random placement: the incumbent uniform draw. The comparator.
- E, error-placed: section 2.
- S, shuffled accumulator (attribution, P8 item 3): the same anchoring with the accumulated errors
  permuted across cells, so anchors come from an error-blind cell. E must beat S for the claim to be about
  ERROR placement and not about data-anchored draws in general.
- O, oracle (harness positive control): anchors taken from the planted cell by construction. If O does not
  beat R, the fixture is blind and every reading is REFUSED.
Equal budget means: the same candidates per scale per block, the same scales, the same block size, the
same row cap, the same generator consumption.

## 5. Endpoint, bars, readings

Endpoint: units at the solve, paired per seed, d = units(R) - units(E).
- MET: the one-sided 95% lower bound of the mean of d is above 0, AND E's held-out accuracy is not below
  R's by more than 0.02 (lower bound of the paired difference), AND the same bound for units(S) - units(E)
  is above 0, AND O beat R.
- Reachable RED (P8 item 1): on the unplanted twin the same test must read NOT MET (a claim that fires
  with no planted cell is a claim about something else). If it reads MET there, the reading on the planted
  fixture is reported as "anchoring helps", not "error placement helps".
- NULL: lower bound not above 0 with mde at or below the dev block's observed effect. Underpowered (mde
  above it): INCONCLUSIVE, not a null (P8 amendment item 4).
- HARM: E needs more units than R, upper bound of mean d below 0, or E's accuracy below R's past 0.02.
- Censoring: if more than a quarter of the seeds are censored in R or in E, the block is UNREAD and the
  fixture goes back to the reviewers; censored runs are never dropped and never replaced.
Reported beside every reading: units and accuracy per arm per seed, candidates drawn, censored counts,
how often the parent cell was the planted one (E) and the unclaimed bin.

## 6. Seeds (PROPOSED; none is usable until the coordinator sends the board line)

- Dev block 9700-9707: sizing only. It fixes `a`, the fixture values of section 3 and the accuracy bar,
  estimates the paired SD, and sets N for power .8 at one-sided .05 for the dev effect. Nothing from it is
  ever a reading.
- Confirmatory block 9720-9743 (24 seeds) with reserve 9744-9751. If the sizing asks for more than 32,
  the plan returns to the reviewers before any confirmatory seed. Reserve seeds are used only to reach
  the sized N, in order, never to replace a seed.
- Order of events: dev block; a dated line here with every fixed value and N; reviewers' read; then the
  confirmatory block in one launch. No look before all sized seeds have run.

## 7. Dispositions

- MET: credited at its measured scale only (the fixture's units). It adopts NOTHING on the live path by
  itself. The next steps are separate and named: an engine-level A/B on the journaled percept stream on
  Luan's machine with the fingerprints, then the first live restart on it as Luan's own yes.
- NULL (P8 as POLICIES words it): the code stays off every live path under a `dormancy_gate.EXEMPT` row
  of disposition `scale-retest` naming this file's NULL-RECORD; no deletion before ONE re-test at 10x on
  the units axis, unless the result is a measured harm past the bar above or a structural null (stated
  with its argument and the argument's own check). A second null at 10x removes it (P8 item 5).
- HARM: deleted without a re-test, recorded.
- INCONCLUSIVE: no deletion and no credit; one sized re-run is owed.

## 8. Build scope, once this text is confirmed (not before)

- Opt-in only: a keyword on the benchmark's own fit call selects the anchored draw (a sibling of
  `candidate_lifecycle.draw_and_score`). The default path is byte-identical: same generator consumption,
  same rows, the existing fingerprint pins unchanged; a red compares a default fit before and after.
- The benchmark is an instrument (fixture, four arms, the reading). The grower and the engine do not call
  the anchored draw. Nothing runs on, reads or writes the live home; no brain.py edit.
- Reds, own commit: the default-path identity; the oracle beats random on a tiny planted case; the
  shuffled arm uses the same anchors count as E; the accumulator credits every fitted row exactly once;
  the reading refuses a block with a seed missing.
- Runs in the cloud on fixtures; no heavy run, no machine-pinned value.

## 9. Open point for the reviewers: what "cell" means while placement is provisional

- Reading A (this draft): a cell is an INPUT-SPACE cell, the rows a unit wins. It needs no density and
  no map. The new unit's label records its parent; its map position stays the provisional draw and stays
  unread. Under A, T13 is the first consumer of a growth label (the parent/territory field), NOT of map
  position, and the design row's words "placement's first consumer" are only partly met: no charge is
  claimed for position.
- Reading B: a cell is a MAP position, the new unit is placed beside its parent on the map and something
  reads that position. That needs the density G4 Part B has not recorded and a reader of position that
  does not exist; it would wait for both.
The author recommends A now, with B named as owed after G4 Part B, and asks the reviewers to rule.
Other questions: (1) is S the right attribution control, or should it be a data-anchored draw from a
uniformly chosen row; (2) is the 0.02 accuracy margin (T4's) right here; (3) is one constant `a` chosen
on dev seeds acceptable, or must it be fixed now; (4) whether the benchmark belongs at the fit level as
drafted, or must run through the engine on the synthetic percept stream from the start.

## 10. Pre-mortem (how this could mislead)

- The fixture could favour anchoring by construction. Guard: the unplanted twin and arm S.
- Selection already reads the error, so the draw may add nothing at this width: then the honest result is
  a null at this scale, and the units axis re-test is where a wide-input effect would show.
- An anchored draw could overfit the fitted rows. Guard: the held-out accuracy bound in MET.
- Dev choices could leak into the claim. Guard: disjoint dev and confirmatory seeds, a dated freeze line.
