# One-grower T13: an error-directed candidate draw. PRE-DATA PLAN, r4, 2026-12-05 20:10Z commit clock

CLOSED 2026-12-05: UNSIZED at width 64 (section 18). Nothing below is in force for a new run.

Status: r4, OUT FOR REVIEWERS A AND B; in force only from their confirmation of this commit AND a fresh
dev block on the board. r3 (confirmed at f2ae8da3) ran its dev block once and REFUSED (sections 14 and
15). r4 is the ONE re-cut the reviewers allow (section 15, term 3); it changes only the weight set, how
the one `a` is chosen and the dev seeds. Every other line of r3 stands. Changes from r3: section 15.
The file keeps its DRAFT name so earlier references resolve.
Clocks, said once: times without a label are the commit clock (UTC). Times quoted from relays (20:17Z,
20:19Z and the like) are the coordinator's labels, which ran about 45 minutes ahead of the commit clock
earlier today. The commit order is what shows that each text preceded its data.
PRE-DATA for r4: no seed of r4's dev block has run (the block is not yet claimed). What has run: r3's
dev block 9752-9759 (R and O only; spent and EXPOSED to r4; section 14) and the mechanics smoke on the
exposed red seed 9950 (section 12). r4's weight set was chosen AFTER seeing section 14's table, and
says so (section 15, term 2).
Board: SEEDS.md at 94 lines, sha256 7b542021eedd127b10e6a12df584e4cd978e183e4153be8b30f6ec1121ec52a2;
L91 dev 9752-9759, L92 confirmatory 9720-9743, L93 reserve 9744-9751; no collision (SHOWCASE-EXP's
largest used seed is 9711). Named risk: SHOWCASE's same64/run_shuf.py accepts any --seed, so a future
S64-SHUF run at s >= 20 would reach 9720.
What may run: NOTHING until A and B confirm r4 and the board enters a fresh 8-seed dev block (r3's
9752-9759 are spent and refused by the code). Then that dev block only, in the cloud. The confirmatory block waits for the dated VALUES LINE of section 6 and the reviewers' read of
it. Any change to this text is a dated amendment below it, written before the data it applies to.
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
test at 10 times the input width, the same one `a`, the same bars and controls.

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
   existing unit with the largest response on that row. Rows on which no unit responds go to one
   "unclaimed" bin, which is a cell like any other. Credits are SUMMED over blocks. This reads the
   response matrix the fit already holds; no extra pass.
2. A CELL is an input-space cell: the rows one unit wins (or the unclaimed bin). The parent cell is the
   cell with the largest summed credit among the cells that hold at least one row at this block (ties:
   the unclaimed bin first, then the lowest unit index).
3. Anchor rows are sampled from the parent cell with probability proportional to their residual energy.
   Each candidate keeps the incumbent's own uniform draw `u` and is moved toward its anchor:
   `W = Lam * (a * sqrt(d / 3) * unit(x_anchor - mean) + (1 - a) * u / Lam)`, bias as the incumbent
   draws it. The factor sqrt(d / 3) is the RMS norm of `u / Lam` (uniform in [-1, 1]^d; 4.6 at d = 64),
   so that `a` is a mixing weight between two terms of the same size. Same in every anchored arm.
4. Generator use (B): the uniform draw `u` comes from the model's own generator exactly as today (same
   order, same count) in EVERY arm; anchor sampling has its OWN stream, keyed by a string (arm name, seed,
   block index). A red checks that `u` is identical across all arms on one seed.
5. `a` (r4, FORM P; section 15 term 2). ONE constant from {0.1, 0.2, 0.25}, chosen on the dev block
   from arms R and O ALONE (E, S, G and S-cell out of view), shared by EVERY anchored arm (E, S, G,
   S-cell, O) and carried unchanged into the 10x re-test. G has no `a` of its own (r3's own-`a` rule for
   G is withdrawn with the weight set it was chosen from). Rule in section 3.
6. Scoring, the acceptance bar, the block size and the readout solve are the incumbent's, untouched. The
   stop rule is the incumbent's EXCEPT the train-RMSE stop, which is off in the benchmark (section 3).
   The parent id is recorded in the BENCHMARK's rows only; no birth-label field is added (A).

What it is not: no new learning rule, no change to selection or pruning, no map-position change.

P2 line (B): the taught path's `targeted_source` TRAINS a candidate against the current residual; this
moves where an UNTRAINED candidate is drawn, for the percept grower. They are two proposers of
residual-directed candidates. If T13 is MET, they are not both left live: the next plan compares them
through the one candidate lifecycle (`candidate_lifecycle`) and adopts the better or merges them.

## 3. Fixture and score: the error confined to one planted cell

Generated, no real data.
WIDTH (A's condition): 64, the live percept width as the Brain builds it, read from the code and not
tuned: the Brain hands the grower `res["percept"]` (`engine/brain.py:2788`), which is the arm loop's
`encode_multimodal` vector (`engine/autonomous_loop.py:1755`, categorized by its `GrowingLearner()`,
line 281, default `dim=N`), and that `N` is `sensorimotor/spike_preprocessing.py:32`, `N = 64`. The
benchmark reads the same constant (`growth_campaign.t13_width`). The VALUES LINE repeats the number; if
the code says another number on that day, the fixture moves to it. Width is also the scaling axis.
Shape: K well-separated clusters. In K - 1 clusters the label is the cluster id. In ONE planted cluster
the label is decided by a fine structure inside the cluster (2K sub-clusters at distance `fine` from the
centre, two labels alternating), so after the easy units are in, the remaining residual sits in that
one cell. The unplanted twin spreads the same 2K sub-clusters two per cluster over all K clusters.
Fixed, not tried: 1000 rows per fit (the engine's buffer cap); cluster noise 0.05 per dimension; a
sub-cluster's noise of norm about fine / 3. Scales, candidates per scale, block size, the derived cap
and patience 48 are the engine's current defaults.
THE SCORE (changed from r2; reason in section 12). r2 scored "units at the fit's own stop: train RMSE
below `eps_tol`". On this fixture the engine's `eps_tol` 0.28 ends every arm at 3 to 4 units at held-out
accuracy 0.50 to 0.73, so that measure cannot separate any two arms (a blind measure, P8). r3: the
benchmark runs the fit with the train-RMSE stop OFF (`eps_tol` 0; growth ends on the fit's own patience
or cap), and a run's score is the FEWEST units, in admission order, whose readout reaches the held-out
accuracy bar. The readout of a prefix is the fit's own ridge solve over the fit rows with only those
units. A run in which no prefix of the shipped units reaches the bar is CENSORED and is scored worse
than any solve: cap plus one block of units.
TEST ROWS (A's condition): 500 fresh rows per seed, drawn once from the fixture's own generator (keyed
by seed, width, K, fine, planted; never by arm) after the 1000 fit rows. EVERY arm and EVERY prefix on
a seed is read on those same 500 rows. No fit sees them.
Disclosed: the engine's own stop is therefore not what is measured; a MET says nothing about where the
live engine stops growing.
What the dev block fixes, in this order, from arms R and O ONLY (B's condition: the dev driver runs
only R and O until the fixture and the bar are fixed, writes a marker row in its log at that point, and
the log shows no E, S, G or S-cell run before the marker):
- Fixture candidates (K, fine), tried in this fixed order: (6, 0.10), (6, 0.05), (6, 0.20), (4, 0.10),
  (4, 0.05), (4, 0.20), (8, 0.10), (8, 0.05).
- The bar for a candidate: the highest of 0.99, 0.95, 0.90 that R reaches on at least 7 of the 8 dev
  seeds. No such bar: the candidate does not qualify.
- The candidate's `a` (r4, with reviewer A's fold): O runs at each of 0.1, 0.2 and 0.25; the values are
  ranked FIRST by the number of seeds on which O is censored at the bar (fewer wins), THEN by O's mean
  score over its SOLVED seeds, THEN the smaller value; `a` = the first in that order. If O is censored
  on every seed at every value, the candidate does not qualify. A candidate qualifies iff a bar exists and O
  beats R (the paired test of section 5, 8 seeds) at that `a`. The FIRST qualifying candidate is the
  fixture, and its `a` is THE `a`. None qualifies: stop, nothing further is run, and T13 closes at width
  64 (section 15, term 3).
Disclosed: choosing `a` by O's mean and then testing O against R on the same seeds favours the
qualification; it is a qualification, not a reading, and O must beat R again on the confirmatory block.
Nothing is then chosen with E, S, G or S-cell in view. Every run of every
value tried on the dev block is logged with the evidence.

## 4. Arms (each seed runs every arm on the same data, the same `u`, the same budget)

- R, random placement: the incumbent uniform draw. The comparator.
- E, error-placed: section 2.
- S (bar), fully error-blind anchoring: a cell chosen uniformly at random, rows sampled UNIFORMLY in it.
- G (bar), residual-weighted anchoring: anchors sampled from ALL fitted rows in proportion to their
  current residual; no accumulator, no cells. The cheaper form of the same idea. Same `a` as
  every anchored arm (section 2 point 5).
- S-cell (report only): a random cell with residual-weighted rows (r1's S). It binds nothing; read with G
  it shows whether a gain comes from the cell choice or from the row weighting.
- O, oracle (harness positive control): anchors from the planted cell by construction (a
  red checks its anchors lie only there).
Equal budget: the same candidates per scale per block, the same scales, block size and row cap.
Losing positions, recorded: B's "no extra arm"; A's r1 S as the attribution bar.

## 5. Endpoint, bars, readings

Endpoint: the score of section 3 (fewest units to the bar; censored = cap plus one block), paired per
seed. Every "X beats Y" below is the same test: the one-sided 95% lower bound of the mean paired
difference score(Y) - score(X) above 0. A paired sign test is reported beside every mean.
- Harness: O beats R, AGAIN on the confirmatory block (A and B: qualifying on the dev block does not
  carry). If not, the fixture is blind and every reading is REFUSED.
- MET for the accumulator needs ALL of: E beats R; E beats S; E beats G, each on its own test at .05;
  the accuracy condition below; E censored on no more seeds than R. A tie between E and G goes to the
  cheaper form, G.
- The accuracy condition (A's condition; r2's "held-out accuracy" no longer says anything AT the bar,
  where every solved run has the bar's accuracy by construction). Replaced by: accuracy AT THE FIT'S
  END, i.e. the readout over ALL shipped units when the fit has ended on its own patience or cap, on
  the same 500 test rows. E's must not be below R's by more than 0.02 (lower bound of the paired
  difference). It guards against an anchored draw that reaches the bar sooner and ends worse. Said
  plainly: on the smoke seed every arm ended at 1.000, so this may sit at the ceiling and bind nothing;
  it is kept because it costs nothing and its failure would be a harm. The dev block's paired spread of
  it is reported with the VALUES LINE.
- G's own reading, written now: if E does not beat G, and G beats both R and S on the same block, the
  finding is "residual-weighted anchoring helps": G becomes the candidate for the engine comparison and
  the accumulator is not built.
- The reading between (A): E beats R but does not beat S, and G's own reading does not apply = "anchoring
  on data helps; error information not shown". Neither the accumulator nor G is built on it.
- Reachable RED (P8 item 1): the confirmatory launch also runs R and E on the unplanted twin, same
  seeds, same values. There the E-beats-R test must read NOT MET. If it reads MET there, a
  planted-fixture gain is reported as "anchoring helps", never as "error placement helps".
- What a MET may be called (A): "the mechanism works where the error is confined by construction". It is
  a positive control for the mechanism, not a capability result. E's share of O's gain is reported.
- NULL: E does not beat R, with mde at or below the smallest effect of section 6. mde above it:
  INCONCLUSIVE, not a null (P8 amendment item 4). The mde of a NULL or INCONCLUSIVE reading uses the
  P8 figure, power .8 (one-sided .05); the .93 of section 6 is only for sizing the three-bar MET.
- HARM: R beats E by the same test, or E's accuracy at the fit's end below R's past 0.02.
- If more than a quarter of the seeds are censored in R, the block is UNREAD and the fixture goes back to
  the reviewers. Censored runs are never dropped and never replaced.
Reported beside every reading: score, units shipped and accuracy at the fit's end per arm per seed,
candidates drawn, censored counts, how often the parent cell was the unclaimed bin (E).

## 6. Seeds (r4: a fresh dev block PENDING the board; none runs before A+B confirm r4)

- r4 dev block: 8 fresh seeds, PENDING a board claim (asked of the coordinator with r4). Sizing and the
  fixed values of sections 2 and 3 only. Nothing from it is ever a reading. Entered in code
  (`growth_campaign.T13_DEV_SEEDS`, empty until then) by a dated line with the board line and sha.
- L91, r3's dev block 9752-9759: SPENT and exposed (section 14); refused by the code
  (`growth_campaign.T13_SPENT_SEEDS`).
- L92, confirmatory block 9720-9743 (24 seeds). L93, reserve 9744-9751.
- The benchmark refuses a seed outside its registered family, and refuses L92 and L93 while the VALUES
  LINE is not entered in code (`growth_campaign.T13_VALUES is None`).
- Smallest effect, FIXED NOW (A): 10% of R's mean score, R's mean measured on the dev block from R
  alone. N is sized on that, not on the dev effect of E. The VALUES LINE states that 10% in units beside
  the block size (one unit per block); if it is under one block the line says so (the sizing may then
  pass 32 and come back to the reviewers).
- SD used for sizing (B): E, S, G and S-cell run on the dev block at THE `a`, after the fixture-fixed
  marker, for this only. The SD is the LARGEST of the paired SDs of (R - E), (S - E), (G - E), times 1.353 (the upper 80%
  bound of an SD from 8 seeds).
- Cost in power of three bars (B): MET needs three tests at once, so each is sized at power .93 (one-sided
  .05) for the smallest effect, which keeps the conjunction at about .8 if the three were independent
  (they share E, so this is the cautious side). If that N is above 32, the plan returns to the reviewers
  before any confirmatory seed. Reserve seeds only complete the sized N, in order, never replace a seed.
- Order: dev block; a dated VALUES LINE here with the fixture (K, fine), the width and where the code
  sets it, the bar, THE `a`, R's dev mean, the 10% in units, the SD bound, N; the reviewers'
  read; then the confirmatory block (with the twin) in one launch. No look before all sized seeds ran.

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

## 8. Build scope (built at 1d1ac1d7 under Amendment A, brought to r3 with this commit)

- Opt-in only: `candidate_lifecycle.draw_and_score(..., move=None)` and `NGSNN.fit(..., anchor=None)`
  (+ `stop_`). The default path is unchanged: same generator consumption, same rows; the 14 lifecycle
  fingerprint values computed in the cloud are identical before and after.
- The benchmark is an instrument at the FIT level (accepted by both reviewers), in
  `instruments/growth_campaign.py`: fixture, `T13Anchor`, `t13_run`, `t13_score`, `t13_beats`,
  `t13_reading`, `t13_size`, `preflight_t13`, the three seed blocks. The grower and the engine do not
  call the anchored draw. The opt-in code carries a dated benchmark exemption (B; expires 2026-12-31).
  Nothing runs on, reads or writes the live home; no brain.py edit.
- Dev driver: `t13_dev_block_1205.py` (same folder). Smoke: `t13_smoke_9950_1205.py`.
- Reds (tests/test_t13_error_placed.py): default-path identity; `u` identical across arms; the oracle's
  anchors lie only in the planted cell; S samples uniformly (no residual read); G reads no cell; the
  accumulator credits every fitted row exactly once; a censored run scores cap plus one block; the
  reading refuses a block with a seed missing; confirmatory and reserve seeds refused before the values
  line. Dropped from r2's list, said plainly (accepted by A and B): "O beats R on a tiny planted case"
  is an empirical claim, not a unit test (on the one smoke seed O was not ahead); it is replaced by the
  dev-block qualification and the confirmatory harness test.
- Runs in the cloud on fixtures; no heavy run, no machine-pinned value.

## 9. Settled with the reviewers

"Cell" = input-space cell (both); the map reading waits for G4 Part B. Controls as in section 4 (settled
18:56Z). Fit level accepted. The endpoint change, the fixture list chosen on O against R, the anchor
norm and the dropped red: accepted as pre-data by both (20:17Z). G's own `a`: settled 20:19Z.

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
  a null at this scale, and the input-width re-test is where a wide-input effect would show.
- An anchored draw could overfit the fitted rows. Guard: the score is read on fresh test rows, and the accuracy bound at the fit's end.
- Dev choices could leak into the claim. Guard: disjoint dev and confirmatory seeds, a dated freeze line.

## 11. What changed from r2 (frozen 19:30Z), all before any T13 seed

1. Score: units at the fit's train-RMSE stop -> fewest units to a held-out accuracy bar with that stop
off (sections 3 and 5). 2. The bar is a rule (section 3). 3. The fixture values are a fixed ordered
list qualified on O against R at all three `a` (section 3); the driver runs only R and O first and
marks its log. 4. Anchor norm sqrt(d / 3) (section 2 point 3). 5. `a`: E's by E's mean, G's by G's own
mean, ties to the smaller (section 2 point 5). 6. Sizing SD = the largest of three paired SDs
(section 6). 7. Accumulator made exact (section 2 points 1 and 2). 8. One red dropped by name
(section 8). 9. The twin runs with the confirmatory launch (section 5). 10. Width named with its code
site (section 3). 11. The accuracy condition is read at the fit's end (section 5). 12. Test rows
stated (section 3). 13. O must beat R again on the confirmatory block (section 5).
One wording correction to the author's 20:10Z relay, for the record: the bar rule in the file was and
is "at least 7 of the 8 dev seeds"; the relay said "all 8". The reviewers to say which they accepted.

## 12. The smoke on the exposed seed 9950 (mechanics only; never a reading; not a dev seed)

File: `t13-smoke-9950-1205.jsonl`, produced by `t13_smoke_9950_1205.py` (fixture (6, 0.10), a 0.5,
width 64, one seed). Units shipped / held-out accuracy at the fit's end:

| arm | engine stop, eps_tol 0.28 | stop off, eps_tol 0 | fewest units to 0.90 / 0.95 / 0.99 |
|---|---|---|---|
| R | 4 / 0.640 | 144 / 1.000 | 8 / 13 / 35 |
| E | 3 / 0.500 | 201 / 1.000 | 6 / 9 / 20 |
| S | 3 / 0.500 | 185 / 1.000 | 6 / 8 / 35 |
| G | 3 / 0.500 | 324 / 1.000 | 6 / 8 / 20 |
| S-cell | 4 / 0.656 | 402 / 1.000 | 6 / 18 / 41 |
| O | 4 / 0.732 | 336 / 1.000 | 7 / 27 / 40 |

What it is used for: the left column is the reason for the score change (every arm stops at 3 to 4
units, far below any bar). Said plainly: the rules of sections 2 and 3 (the bar list, the candidate
list and its order, the anchor norm) were written AFTER this one seed had been seen with the stop off,
so this seed is exposed to them; it is in no T13 block and no value was fitted to its numbers. Also
visible and disclosed: on this one seed O is behind R at 0.95 and 0.99. Whether the first candidate
qualifies is the dev block's question, by the rule of section 3; a fixture on which the oracle does not
beat random reads REFUSED, never as a result.
Engine finding routed separately (not T13's): with one-hot targets over K categories the empty
predictor's RMS error is sqrt(1 / K), below 0.28 from K = 13, so the engine's stop can fire before one
unit is grown (owner list; test in tests/test_ngsnn_eps_stop_many_classes.py).

## 13. Dated lines after the confirmation (2026-12-05 19:50Z commit clock; before any dev seed)

r3 CONFIRMED by reviewers A and B at f2ae8da3 (relay received 19:39Z): r3 is in force. Rulings: the bar
is "at least 7 of the 8 dev seeds" as the file says; the 9950 disclosure is sufficient; the clock note
is accepted.
Line 1 (B's pin; A agrees the stop-and-return rule must be followed). If NONE of the eight fixture
candidates of section 3 qualifies, that is not a quiet REFUSED followed by a longer list. It is a FINDING
with its scale: "with perfect knowledge of where the error is, anchoring did not beat a random draw on
eight fixtures at width 64". It goes to A and B for a P8 disposition, and NO second candidate list runs
on the spent dev block 9752-9759.
Line 2 (A). The strict expected-fail test tests/test_ngsnn_eps_stop_many_classes.py has an owner and an
expiry written beside it in the test file (owner: the one-grower build thread, PR 23; expiry
2026-12-31, checked by a test that goes red after that date), so it cannot sit as a permanent quiet red.

## 14. Dev block outcome, 2026-12-05 20:10Z commit clock: NO CANDIDATE QUALIFIES. STOPPED; with A and B

The dev block 9752-9759 ran once, in the cloud, at 717a9f58 (driver `t13_dev_block_1205.py`). Evidence:
`t13-dev/dev-log.jsonl` (256 rows: 8 candidates x (8 R + 24 O); arms in the log: R and O only; no
"fixture-fixed" marker row, so E, S, G and S-cell never ran) and `t13-dev/values.json`. By section 3
and line 1 of section 13: nothing further was run, no second list runs on this block, and the block
is SPENT. `T13_VALUES` stays None; no confirmatory or reserve seed can run.

Every candidate had a bar (R reached 0.99 on all 8 seeds; R ended at accuracy 1.000 everywhere but
one seed at 0.99). The rule failed on "O beats R at EVERY one of the three `a`". O against R at the
0.99 bar, mean paired difference score(R) - score(O) in units / one-sided 95% lower bound / seeds won
by O - by R; R's mean score beside it:

| (K, fine) | R mean | a = 0.25 | a = 0.5 | a = 0.75 (O censored on) |
|---|---|---|---|---|
| (6, 0.10) | 36.0 | +16.1 / +10.5 / 8-0 | +2.3 / -9.1 / 6-2 | -703 / -825 / 0-8 (7 of 8) |
| (6, 0.05) | 51.8 | +21.4 / +8.2 / 7-1 | -28.5 / -82.2 / 3-5 | -749 / -761 / 0-8 (8) |
| (6, 0.20) | 26.0 | +8.4 / +4.2 / 8-0 | -2.3 / -9.3 / 4-4 | -775 / -781 / 0-8 (8) |
| (4, 0.10) | 21.3 | +7.3 / +2.6 / 6-1 | -9.3 / -31.0 / 4-2 | -686 / -868 / 0-8 (7) |
| (4, 0.05) | 32.5 | +10.0 / -1.5 / 6-2 | -90.1 / -276.1 / 5-3 | -679 / -844 / 0-8 (7) |
| (4, 0.20) | 17.1 | +3.3 / +0.2 / 6-2 | -6.4 / -16.6 / 4-4 | -784 / -787 / 0-8 (8) |
| (8, 0.10) | 65.1 | +29.9 / +10.4 / 7-1 | -12.8 / -67.5 / 5-3 | -656 / -803 / 0-8 (7) |
| (8, 0.05) | 89.3 | +47.4 / +29.3 / 8-0 | -147.5 / -378.2 / 6-2 | -712 / -732 / 0-8 (8) |

What the numbers say, without a reading (the dev block is never a reading):
- a = 0.75: the oracle is censored on 7 or 8 of 8 seeds on every fixture and ends its fit at accuracy
  0.75 to 0.90. With three quarters of every candidate pointed into one cell, the fit no longer
  covers the other clusters.
- a = 0.5: O does not beat R on any fixture (lower bound below 0 on all eight).
- a = 0.25: O beats R on seven of the eight fixtures by the plan's test, not on (4, 0.05).
So the finding is NOT the plain sentence pinned in section 13 line 1 ("with perfect knowledge of
where the error is, anchoring did not beat a random draw on eight fixtures at this width"). As
measured it is: at width 64, an oracle-anchored draw beat the uniform draw only at the weakest
mixing weight tried, lost its advantage at 0.5, and broke the fit at 0.75. The qualification rule
(all three weights) was the author's, written before the data, and it is the rule that refused.
For A and B, P8 disposition asked. The author's position, to be challenged: (1) nothing here is a
result for E, S or G: they never ran; (2) this dev block cannot be reused, and no value may be chosen
from the table above for a re-cut on the same seeds; (3) a re-cut (for example the mixing-weight set
moved down, chosen for a stated reason and not from this table alone) would be a NEW pre-data plan
on a fresh board-claimed dev block, and the table above is exposed to it and must be disclosed in
it; (4) if the reviewers read this as a null for anchoring at this scale, the P8 null branch of
section 7 applies as written (code stays off every live path, scale-retest row, one 10x re-test).

## 15. r4: the reviewers' terms after the r3 dev outcome (decided by A and B over three rounds)

Term 1, disposition of the r3 dev outcome (wording as decided): "REFUSED as a test of the
error-directed draw (instrument fault, P8 item 4: no NULL-RECORD, no deletion clock), with a dated dev
observation, not a reading, about the oracle at its stated scale: width 64, 8 fixtures, 8 dev seeds;
helps at 0.25, gone at 0.5, breaks coverage at 0.75."
Term 2, the qualifying rule, FORM P (stands by the tie rule: A voted P, B voted Q). Weight set
{0.1, 0.2, 0.25}. Reason, from the mechanism: with the anchor term scaled to the random term's size
(section 2 point 3), a weight above about 0.25 lets the anchor exceed a third of the random part, and
candidates aimed mostly into one cell stop covering the rest of the input, which is what 0.75 did in
r3's dev block. Disclosed: this set was chosen AFTER seeing section 14's table; 0.25 is the only value
in it that was seen. One `a` is chosen from R and O alone and shared by every anchored arm (section 2
point 5, section 3). O must beat R again on the confirmatory block. The bar stays "at least 7 of the 8
dev seeds".
  Losing position, recorded: FORM Q (O beats R at EVERY weight in the set; each anchored arm keeps its
  own best weight). Its reason: O anchors in the planted cell from the first block while E follows a
  moving error, so an `a` tied to O could handicap E into a false null.
  LIMIT OF r4, said plainly: that risk is real under FORM P. A NULL for E at an `a` chosen on O may say
  "E does not help at the oracle's best weight", not "E does not help at any weight in the set". The
  disposition of any NULL must quote this limit.
Term 3, ONE re-cut only: r4 is it. If r4 also refuses (no candidate qualifies), T13 closes at width 64
and the anchored code (`draw_and_score(move=)`, `NGSNN.fit(anchor=)`, the benchmark's T13 section)
goes to its P8 or P3 disposition AT ONCE, not on its 2026-12-31 exemption date.
Term 4: anchoring only a FRACTION of the candidates is a different mechanism. It needs its own design
row with its own reason, inherits section 14's table as exposed, and is never a way around term 3. It
is not part of r4.
Code brought to r4 with this commit (nothing run): `T13_A_VALUES = (0.1, 0.2, 0.25)`;
`T13_SPENT_SEEDS = 9752-9759` refused by `preflight_t13`; `T13_DEV_SEEDS = ()` until the board line;
the dev driver chooses THE `a` from O's mean per candidate, writes the fixture-fixed marker, then runs
E, S, G and S-cell at that one `a`; it refuses to start with no dev seeds.

## 16. r4 confirmed, and its fold (2026-12-05 ~20:25Z commit clock; before any r4 dev seed)

r4 CONFIRMED by reviewers A and B at c235f0db (relay received ~20:06Z). Folded before the dev block:
1. Reviewer A's pin (B asked to sign it in this fold): censored O runs enter the `a` choice, ranked
   first by censored seeds, then the solved-seed mean, then the smaller value; O censored everywhere =
   the candidate does not qualify (section 3; code `growth_campaign.t13_choose_a`; red
   `test_the_a_choice_ranks_censored_oracle_seeds_first_then_solved_mean_then_smaller_a` plants a
   censored seed).
2. Reviewer B (low): `tests/test_t13_error_placed.py` asserts `T13_DEV_SEEDS == ()`. The dated line that
   enters the board's 8-seed block changes that assert in the SAME commit.
3. DATED SEED LINE (2026-12-05, relay received 20:12Z; fold 98a9824c confirmed by A and B): r4's dev
   block is 9760-9767 (8 seeds), board SEEDS.md line 99, dev, ONE read, owner G3 + PR 23; board at 99
   lines, sha256 cd0abb064540189afcfc0d1dec27fb3fa2d31b468141c399600a8e2a6d2cf681. Clear of 9720-9751,
   of the spent 9752-9759 and of SHOWCASE (max 9711). Entered in code as `T13_DEV_SEEDS` and
   `T13_R4_BOARD_CLAIM`; the test's dev-seed assert changes in this same commit. The block runs once.

## 17. VALUES LINE from r4's dev block (2026-12-05 ~20:30Z commit clock). SIZING EXCEEDS 32: BACK TO A AND B

r4's dev block 9760-9767 ran ONCE in the cloud at 6ea78d98 (`t13_dev_block_1205.py`). Evidence:
`t13-dev-r4/dev-log.jsonl` (65 rows: 8 R + 24 O, then the fixture-fixed marker at row 32, then 8 each of
E, S, G, S-cell; no E, S, G or S-cell row before the marker) and `t13-dev-r4/values.json`. Nothing here
is a reading.
- Fixture: the FIRST candidate qualified, (K, fine) = (6, 0.10). Width 64 (`spike_preprocessing.N`,
  section 3). Bar 0.99 (R reached it on 8 of 8 seeds; R censored on 0).
- THE `a` = 0.25 by `t13_choose_a` (O censored on 0 seeds at every value; O's solved-seed means 28.8 /
  25.6 / 20.8 at 0.1 / 0.2 / 0.25). O beats R at 0.25: mean +16.8 units, lower bound +4.2, 6-1 (O beat
  R at all three values: +8.8 / +11.9 / +16.8, lower bounds +1.5 / +2.5 / +4.2).
- R's dev mean score 37.5 units; smallest effect = 10% = 3.75 units = 3.75 blocks (one unit per block;
  above one block).
- Paired SDs at THE `a` (score of the other arm minus E): R - E 32.8, S - E 31.3, G - E 24.3. SD used =
  32.8; upper bound x 1.353 = 44.4.
- N by `t13_size` (power .93, one-sided .05, effect 3.75, SD 44.4): ABOVE 200 (the function's limit
  returns None). By section 6 ("if that N is above 32, the plan returns to the reviewers before any
  confirmatory seed"): RETURNED. `T13_VALUES` stays None; no confirmatory or reserve seed can run.
- Accuracy at the fit's end: 1.000 for every arm on every seed (E - R = 0 on all 8): the accuracy
  condition sits at the ceiling, as section 5 disclosed.
What drives the SD, seen in the log (stated for the reviewers, not a reading): single seeds far out in
one arm (E 87 on seed 9767 where its other seeds are 13-28; S 103 on 9761; R 69 on 9761). At a 10%
smallest effect the confirmatory block cannot be sized at or under 32 with this spread.
For A and B to rule (the author's options, no recommendation forced): (i) T13 at width 64 stays
unsized and closes as INCONCLUSIVE-UNSIZED with this record (no confirmatory run; the anchored code goes
to its P8/P3 disposition under term 3's spirit); (ii) a larger smallest effect fixed by a stated reason
(not from these numbers) and re-sized; (iii) a confirmatory N above 32 accepted (needs a much larger
board block). The author's lean: (i), since the spread is the measured property of this benchmark and
choosing an effect after seeing it would be fitted.

## 18. CLOSING RECORD, 2026-12-05 (~20:40Z commit clock). T13 closes at width 64: UNSIZED

Decided by reviewers A and B in round 1 (same position, option (i) of section 17), on the values line at
2fe51a51.
1. Record sentence: "error-directed draw at width 64 on this benchmark: UNSIZED. The cost's paired spread
   (SD about 33, from single-seed tails) makes a 10% effect unmeasurable at any affordable N." NOT A NULL:
   P8 item 4, no NULL-RECORD, no deletion clock. Nothing was tested about E (no confirmatory seed ran).
2. N, stated: normal form (z_.95 + z_.93)^2 x (SD_up / effect)^2 = (1.645 + 1.476)^2 x (44.4 / 3.75)^2
   = 9.74 x 140.2 = about 1,366 seeds; the plan's own t-form (`t13_size`, iterated without its 200
   limit) gives 1,368. For comparison only, a 50% share of O's dev gain as the effect (8.4 units) would
   still need 274 seeds by the same t-form (the relay quoted about 170; 274 is this computation with
   SD_up 44.4).
3. Why not (ii) or (iii): any effect chosen now is fitted to these numbers; an N in the hundreds or more
   is out of proportion for a width-64 benchmark, and the 10x re-test would multiply it.
4. The anchored code had no consumer and goes to its P3 dormancy disposition NOW (not on its
   2026-12-31 exemption date), with history kept: `candidate_lifecycle.draw_and_score(move=)`,
   `NGSNN.fit(anchor=)` and `stop_` are returned to their form at 4f71b81c (byte-identical files), and
   the benchmark's T13 section and its seed blocks are removed from `instruments/growth_campaign.py`
   (identical to 4f71b81c again); `tests/test_t13_error_placed.py` is removed with the code it tested.
   It was NOT removed as a null. The last commit holding all of it is 2fe51a51. The two evidence
   scripts stay, marked closed, as the record of what ran. Dormancy, method-dormancy, gradient-claim
   and null-scale gates read the same before and after the removal.
5. Oracle observation (A's wording; B agrees in kind): "Dev observation, not a reading: at width 64 on
   one fixture, an oracle anchor that knows the planted cell reached the 0.99 bar with 16.8 fewer units
   than the random draw (lower bound +4.2, 6-1, 8 dev seeds; also ahead at 0.1 and 0.2). It shows room
   for placement on this benchmark. It says nothing about the error-directed draw E." Never to be cited
   as confirmatory or as "anchoring helps": `a` was chosen on the same seeds.
6. One re-cut only still holds: anything further is a NEW design row with its own reason and a test
   robust to the tails, fixed before any data, inheriting BOTH dev blocks (9752-9759 and 9760-9767) as
   exposed. Not an r5.
7. Seeds: confirmatory 9720-9743 (L92) and reserve 9744-9751 (L93) are RELEASED UNSPENT (never run);
   9752-9759 (L91) and 9760-9767 (L99) are spent dev blocks. The board marks them (coordinator).
Unchanged by the close: the engine finding on the train-RMSE stop (owner list, its own expected-fail
test and owed checks) and the named dependency of section 9a.

Confirmed by A and B at b4c86346 (removal with history kept accepted; B: P8 does not apply because the
code was never adopted or tested as a mechanism). Their two conditions, stated: (1) the last commit
holding the T13 code is 2fe51a51 (item 4 above); (2) a revival comes ONLY as a new design row with fresh
seeds that inherits both dev blocks (9752-9759 and 9760-9767) as exposed, NEVER by a revert or by
restoring the code in place. Board: SEEDS.md at 100 lines, sha256
a54c01501507fc076ca04f9a1c423ef0829660a9bb5c00fca55b4921970efd9b; L92 and L93 RELEASED UNSPENT, L91 and
L99 SPENT, all citing the close at b4c86346.
