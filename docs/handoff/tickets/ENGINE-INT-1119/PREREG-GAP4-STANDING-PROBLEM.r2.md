# PREREG-GAP4-STANDING-PROBLEM.r2 -- pre-registration of the percept standing problem

STATUS: DRAFT. UNFROZEN. This is r2: r1 with the 13 numbered fixes of REVIEW-PREREG-GAP4-STANDING-r1-opus.md folded in.
r1 is untouched. The fold itself is unreviewed (a re-panel or a plain statement that it was only read-checked is owed before freezing).
Date: 2026-11-29. Written by lane gap4-prereg-r2 (read-only planning lane; document only).
Nothing was run: no python, pytest, git or shell, no REPL arithmetic. Every number below that is not quoted from a file is tagged
(hand-computed). A fact I did not read in a named file is tagged HYPOTHESIS. No pilot mean is used anywhere. No arm is called inferior
or harmful: the arms below are conditions, not a ranking.

Sources read: PREREG-GAP4-STANDING-PROBLEM.r1.md and REVIEW-PREREG-GAP4-STANDING-r1-opus.md (both in full). Everything carried from the
verdict, the design, POLICIES.md and the int3 source (head 679990d3, HYPOTHESIS) is carried through those two files, or through r1's own
citations. Source lines marked "re-read by the reviewer" (R1 to R3 below) were re-read by the review, not by this lane. Items the review
did not re-read stay HYPOTHESIS until a reviewer re-reads them.

This file freezes nothing and authorizes no code. It writes down what the verdict ruled, so that the predicate, the budget rule and the
reachable reds exist in a dated document BEFORE any source commit (verdict BUILD ORDER step 1, P8 item 1).

## 0. What is ruled, what is open

RULED by the verdict (carried in substance):
* O1 YES: a standing problem percept.next_category with a pre-registered solved predicate (section 1).
* O2 NO: the strict reading (no default growth until a problem is posed) is refused; it stays the named fallback (section 8).
* O3 YES, declared placement constants, stacking disclosed (section 6). The density VALUE is not approved.
* O6 direction: units, per-episode budget equal to new transitions in the opening turnover, post-fit whole-batch refusal,
  births and spend count adopted units, own opening rule in the Ledger (section 3). Confidence in O6 is low (the verdict says so).
* O7: the rule is keyed on "a ledger is held", no interim refusal is built (section 7).

Source facts re-read by the review (carried from the review, not re-read by this lane):
* R1. The floors row is appended at neurogenesis_engine.py:655 before the gate consult. The consult needs self._model not None (662-666).
  The measurement-only branch scores the retained model and appends (self.ticks, m.n_units, acc) (667-683). Live counters start at 0
  (433-435). growth_stop.py:198-202 refuses an unobserved problem and refuses a batch with spend plus batch above budget. growth_loop.py:80
  has k_max = 3 with the "(O2)" tag. growth_loop.py:206-207 record_attempt with solved sets SOLVED. refit_holdout(n) = min(60, n // 3)
  (ng_snn.py:149-152). The fit's unit bound is the training-row count when l_max is None (ng_snn.py:525) and the loop condition counts ALL
  rows of the fit's window, inherited ones included (527).
* R2. The engine's own comment says buffer_cap = 1000 on the default engine (neurogenesis_engine.py:691; the constructor default itself was
  not read, HYPOTHESIS). With a full buffer the turnover that opens an episode is refit_holdout(1000) = 60 new transitions (hand-computed:
  min(60, 333)), so the budget is 60 units, while the fit's bound is the training rows, 1000 minus 60 = 940 (hand-computed), less the
  inherited units. The budget can therefore bind in principle whenever fewer than 880 units are inherited (hand-computed: 940 minus 60).
  Whether the fit actually grows past 60 before its own stop (eps_tol, stale counter, 528 onward) is not established and needs a run.
* R3. Both early returns (641-642, 651-652) leave no floors row and no trajectory row.

OPEN DECISIONS (named, options stated neutrally, none picked here). Index; each is stated where it arises.
| id | decision | section |
|---|---|---|
| OD-1 | k_max for the standing family (owner-tagged value 3 in the code) | 3.4 |
| OD-2 | the density value and declared site for the first labelled batch | 6.4 |
| OD-3 | the source of the measured SD for the sample-size target | 9.2 |
| OD-4 | the effect or precision target, per endpoint | 9.2 |
| OD-5 | the looks, spending function, futility bound and cap | 9.2 |
| OD-6 | the harness stream parameters that realise the UNSOLVED and SOLVED arms | 4 |
| OD-7 | whether any margin enters the predicate, and in what derived form | 1.4 |
| OD-8 | the seed set or sequential block size for the flip-rate report | 9.2 |
| OD-9 | the last trajectory row has no floors row at the same tick | 1.5 |
| OD-10 | status of the flip-rate report under P1 | 9.1 |
| OD-11 | the budget form against P4d's "relative to a persisted running baseline" | 3.9 |
| OD-12 | the null-scale axis for the budget and predicate attempts | 8 |
| OD-13 | what a failed budget red removes | 8 |
| OD-14 | the stream for the weld-shut red | 4 |

## 0.1 NULL-RECORD format (section 0 of this pre-registration, per the P8 null-scale amendment as described by the review)

Every null this document can produce (predicate, budget, weld-shut, flip-rate) is written as one line with these fields, before any
deletion is considered:
    NULL-RECORD | criterion | attempt set (streams, seeds, buffer fill, inherited-unit count, ticks per run) | scale (units, ticks per
    run, seeds, minimum detectable effect) | instrument controls (section 10 control for that row: passed or failed) | re-test state
    (none yet, or one re-test at least 10x larger on the named axis: planned, done) | routing (HELD or released).
The amendment text itself (POLICIES 946-983) was read by the review, not by this lane; the field list is this lane's rendering of the
review's summary and is HYPOTHESIS until a reviewer checks it against that text. A null on a measured attempt set is a NULL-RECORD line.
Deletion waits for the re-test (section 8). A criterion that cannot go red at all follows the other path (section 8, case i).

## 1. The predicate (O1)

### 1.1 Statement

Standing problem id: percept.next_category (the design's example id; the final id string is part of the commit that opens it).

At a refit decision point, the standing problem reads SOLVED if and only if:

    the held-out accuracy of the PREVIOUS refit (the last trajectory row)
    is STRICTLY ABOVE
    the larger of that SAME refit's two floors (the majority-class floor and the persistence floor).

* The floor row is matched BY TICK to the trajectory row, not by list position. Both rows carry ticks (R1: floors row at
  neurogenesis_engine.py:655, trajectory row at 667-683).
* "Larger of the two floors" is adopted over the design's persistence-only floor (verdict O1 reasoning): answering the majority class
  would otherwise count as solved.
* Like for like: previous row against previous row. The consult precedes the fit and moves no counter.
* The instrument is the refit's held-out slice. The live counters are NOT used: they start at 0 in the constructor (R1, 433-435).
* A never-grown engine has no model and therefore no score. The predicate reads UNSOLVED by construction for it, and the budget and the
  label still apply to its first batch (verdict O1 item 3). This by-construction reading is reported separately and never counts as the
  UNSOLVED arm's red (section 4).

### 1.2 The ledger state stays OPEN for life

No row may write SOLVED for the standing problem. That covers set_state and also record_attempt(solved=True) (verdict O1 item 2; on base,
growth_loop.py:206-207 writes SOLVED on a solved attempt, R1, so a refusal here is a behaviour change with its own red, section 4).
The solved predicate is evaluated each refit and gates growth; it is never persisted as a closing state. A problem that can be closed by a
row would also feed the shared baseline (which reads SOLVED problems only) and corrupt the taught family's currency (verdict J3).

### 1.3 Where it is asked

* The verdict is GrowthStop.should_grow_problem (the one stop rule), fed by observe_problem every refit. It is asked from a new admission
  slot in the engine's refit, not only from the existing growth_gate consult, because that consult needs an existing model and is skipped
  for a never-grown engine (R1, 662-666; verdict O1 item 3).
* The floors are read by the object that holds the engine (PerceptProblem). The growth_gate callable keeps its one-argument signature.
* The slot is asked TWICE per refit: before the fit, for the predicate (a solved problem then costs no fit); and after the fit and prune,
  for the budget and the labels (the batch size exists only then). (verdict O1 item 5)
* A refit refused at either point, WHEN A RETAINED MODEL EXISTS, takes the measurement-only branch: it scores the retained model on the
  fresh slice and appends exactly one trajectory row. Without this the last row never changes, the predicate reads solved for ever and
  the pause welds itself shut (the failure the engine's own comment on the region key names; verdict O1 item 6).
* A NEVER-GROWN engine refused by the slot (at the pre-fit ask or at the post-fit budget ask) has no retained model to score. It cannot
  take the measurement-only branch and appends no trajectory row (R3, and the early returns at 641-642 and 651-652 leave no floors row
  either). The next refit then reads UNSOLVED by construction again. This case is also the bypass red's expected trace (section 4).

### 1.4 No margin in the first build (OD-7)

No margin constant is added. A margin would arbitrate behaviour and so falls under P1; no derivation exists yet (verdict O1). The
pre-registration instead reports the flip rate (section 5).
OD-7, options stated neutrally:
* (a) No margin, ever, if the flip-rate report shows the strict predicate behaves without chatter at the pre-registered precision.
* (b) A margin derived from the instrument's own measured variance (for example the spread of consecutive held-out accuracies), entered
  only by a dated amendment that carries its own Sample size (P1) section.
* (c) Hysteresis (separate enter and leave conditions) derived the same way.
This document chooses none. The choice, if any, follows the flip-rate result and belongs to a later amendment.

### 1.5 Tick matching with no match (OD-9, OPEN)

When the last trajectory row has no floors row with the same tick (possible after a restore; the verdict lists index alignment after a
restore as unverified, section 12), the behaviour is an open decision, not a silent default. Options, stated neutrally:
* (a) The predicate reads UNSOLVED.
* (b) Growth is refused until a matched pair exists, while measurement continues.
* (c) A named error is raised.
This document picks none. Whichever is chosen owes a red: a planted trajectory row with no floors row at its tick, and the observed behaviour.

## 2. What the predicate does and does not claim (disclosures owed before the first labelled batch reaches a durable lake)

2.1 Held-out is per refit only. "Scored on data the growth did not fit" holds for one refit at a time. Inherited units are seeded from
earlier fits and the held-out rows are scattered through the stream (verdict O1, citing neurogenesis_engine.py 612-614 and 712-715,
HYPOTHESIS until re-read), so a row held out now may have trained an earlier unit. The solved reading is a claim about data this refit's
fit never saw, not about data the whole lineage never saw.

2.2 The predicate is a gate on growth, not a measure of improvement. A solved reading says the retained model beat both floors on one
slice. It does not say growth helped, and an unsolved reading does not say growth will help. Labels are provenance (design, section 7).

2.3 The standing problem id does not make the default path a taught problem. The stream is the brain's own percepts; no task was posed
(design, section 2).

2.4 The held-out slice is small and noisy per refit. At a full buffer the slice is refit_holdout(1000) = 60 rows (hand-computed from R1 and
R2; the buffer cap itself is a code comment, HYPOTHESIS for the constructor). The slice size actually used is taken from each run (section 5).

## 3. The budget rule (O6 items 1 to 5)

3.1 Denomination: units, counted by the ledger. Not BudgetValues.first (52), which is the taught text encoder's width (verdict O6 item 1).

3.2 Budget per episode: the number of NEW buffered percept transitions in the turnover that opened the episode (verdict O6 item 2). It
carries no free constant and extends the bound the fit already uses (units at most training rows; R1, ng_snn.py:525). It is adopted over
"beta times the median of own past spends" because beta is None (growth_loop.py 79, HYPOTHESIS) and choosing one would be a constant with
no derivation.

3.3 Turnover: an episode opens when at least refit_holdout(n) new transitions have arrived (R1, ng_snn.py:149-152) AND the predicate reads
unsolved. A turnover while the predicate reads solved draws no budget. This rule owes its own red (section 4, red 5a): a turnover while
the predicate reads solved must draw no budget.

3.4 k_max (OD-1, OPEN). The ledger's new_teaching draws at most k_max budgets per problem lifetime, with k_max = 3 in the code and an owner
tag ("O2", growth_loop.py:80, R1). With turnover renewal, default growth would end at the third draw (hand-computed from k_max = 3: three
budgets). The verdict recommends that the standing family is NOT bound by k_max and is bounded by the turnover rule, the predicate, the
region stop and the prune, but it also says this amends a pre-registered owner value, needs its own decision row before commit 3, and is
not settled. Options, stated neutrally:
* (a) Keep k_max as is for the standing family. Consequence: default growth ends permanently after the third budget unless a new teaching
  episode is posed; the problem stays OPEN and reports UNSOLVED at the limit.
* (b) Exempt the standing family from k_max and rely on the other bounds the verdict lists. Consequence: an owner-tagged value is amended
  for one family; the amendment needs a dated decision row.
* (c) A different bound for the standing family that is itself derived (for example from the lake's measured growth per night).
  Consequence: a new derivation owing its own Sample size (P1) section.
No option is picked here. Commit 3 and the pause (build order step 6) are blocked until the decision row exists.

3.5 The check runs AFTER the fit, in the slot. A batch that would cross the budget is refused whole (growth_stop.py:198-202, R1). Feeding a
cap in advance is not available: the engine's l_max defaults to None on the default brain (verdict J1).

3.6 Spend and births count the same set: the units ADOPTED. Birth rows are written for survivors of the refit's own prune only, before the
model is adopted, so that unsettled (births minus charged spend) stays consistent (verdict O6 item 5).

3.7 The standing family opens through its own rule in the Ledger, not through the shared baseline and not through open_problem as it
stands: that path takes a named refusal when a SOLVED taught problem exists while beta is None, and checks the budget against n_codes,
which the percept path does not have (verdict J3 and O6 item 6).

3.8 Birth rows carry the caller's encoder, not the text-encoder literal. A percept unit journaled under "text_features n_in=52" would be
recorded as a unit of the taught text encoder in an immortal row (verdict J2). Whether a percept unit has an honest value for every field
the birth row requires (w_in, threshold, window, sign, out) is NOT established; the window is the doubtful one (HYPOTHESIS: a percept unit
has none). If it has none, the build must say so rather than invent one.

3.9 Where the allowance and spend persist, and the departure from P4d (OD-11, OPEN). P4d (POLICIES 577-578, as read by the review) says each
problem's growth spends a budget "relative to a persisted running baseline (P1)". The adopted form (new transitions in the opening
turnover) is not a running baseline. This is a DISCLOSED DEPARTURE (P8 item 4). It is not claimed here as a P1 case. Options, stated neutrally:
* (a) Accept the turnover form as a P1 exception, naming which P1 case (a), (b) or (c) it is offered under.
* (b) Record it as a reading of P4d that needs its own decision row.
* (c) Add a persisted running-baseline term derived from the standing family's own past spends once any exist.
Persistence: the allowance (new transitions in the opening turnover) and the spend (adopted units) are held by the Ledger, because the
restart-persistence red (section 4, red 5b) depends on a fresh process folding the same budget. The exact row kind that carries the allowance
is NOT chosen here: a new row kind would enlarge the live writer set, which is the deferred C7 choice (6.5), so this is HYPOTHESIS that the
allowance can be derived from existing rows. Not picked.

## 4. The reachable reds (P8 item 1) -- OD-6 and OD-14 open

The predicate and the pause each owe a demonstration that the outcomes are reachable on the harness stream (SyntheticPerceptStream, named in
the design, section 5). A criterion that cannot go red at all is DELETED, not weakened, under section 8 case (i). Every red below runs on a
throwaway home with an explicit Ledger; none reads the live lake or the daemon.

Red 1, UNSOLVED arm (fix 1). The arm is shown only at a refit where (i) a retained model exists, and (ii) the previous refit's held-out
accuracy is at or below the larger of that refit's two floors. The row is recorded: accuracy, both floors, tick. Expected observation: the
engine then grows at least one unit, the units are labelled and journaled. The first-refit case of a never-grown engine (UNSOLVED by
construction, 1.1) is reported separately and does NOT count as this arm's red.

Red 2, SOLVED arm. A stream and seed on which the predicate reads SOLVED at one or more refits (previous held-out accuracy strictly above
the larger floor, retained model present). Expected observation: the engine refuses growth at the pre-fit ask, costs no fit, still appends
its measurement-only trajectory row, and grows no unit.

Red 3, re-grow arm (the weld-shut red). After a refusal in the SOLVED arm, a later refit whose previous held-out accuracy is not above the
larger floor must grow again. This red fails if refusal froze the last trajectory row. It needs a stream that moves from above-floor to at or
below floor (a stated non-stationarity); without one, a non-growth would read as a broken branch when the cause is a stream that never dropped.
The stream is OD-14, open:
* (a) A synthetic stream with a scheduled distribution change.
* (b) A concatenation of a stream that reads solved and a stream that reads unsolved.
* (c) Real recorded percepts on a throwaway home, accepting the red may not occur.
Not picked here. The stream is stated in the record of the run before the run.

OD-6, the stream parameters that realise Red 1 and Red 2:
* (a) Parameters chosen by hand and recorded with the run that shows both readings occur.
* (b) Parameters swept over a pre-registered grid and the cells where each reading occurs reported.
* (c) Recorded copies of the brain's own percepts on a throwaway home only (never a read of the live lake or the daemon), accepting that
  either arm may not occur.
Not picked here. I did not read the stream's parameters, so I state none (HYPOTHESIS that it has tunable difficulty).

Red 4, bypass (first buildable commit). A never-grown engine given a refusing slot must grow nothing. On base it grows, because the gate
consult needs an existing model (R1, 662-666; verdict O1 first commit). It is a behaviour failure on base, not a TypeError, since the slot is
an attribute set after construction (like transition_sink). Expected trace after the fix: no model, no floors row, no trajectory row (R3,
1.3). This red also covers "first growth is inside the rule" (fix 5c): the first batch of a never-grown engine is subject to the slot's
predicate, budget and label.

Red 5, reds from the verdict's build order step 6 (fix 5):
* 5a. A turnover while the predicate reads solved draws no budget.
* 5b. A fresh process folds the same budget (restart persistence of the allowance and spend, 3.9).
* 5c. First growth is inside the rule (covered by red 4, as stated there).
* 5d. record_attempt(solved=True) and set_state SOLVED on the standing problem are refused. On base growth_loop.py:206-207 writes SOLVED (R1),
  so this is a behaviour red.

Red 6, no-slot control (not the method itself). An engine with no slot attribute is byte-identical to today (verdict O7, build step 2;
tests/test_grower.py byte-identity tests, named in the verdict).

Red 7, the budget red. Section 8.

Restart pair scope (fix 8). The restart tests are Brain-level (tests/test_brain_growth_restart.py, per the verdict) and, under the verdict's
J6, no Brain holds a GAP4 ledger before plan step T2. The expectation is therefore split:
* Now: engine-level labelled growth on a throwaway home with an explicit Ledger (reds 1 to 5).
* Now: the restart pair's growth-reaching arm on the None-arm (unlabelled) path, since no ledger is held.
* At T2 only: the labelled restart.
Section 10's "restart pair still skips" row names the path it checks.

## 5. Flip-rate report

For the arms of reds 1 to 3, and for a recorded copy of the default stream if one is run (throwaway home only, 4 OD-6 (c)), report how often
the predicate changes reading between consecutive refits:
* the count of refits, the count of refits that read solved, the count of consecutive-refit changes (solved to unsolved and unsolved to
  solved separately), reported per seed and pooled;
* the held-out slice size per refit, taken from the run, not assumed;
* it does not pick a margin and does not claim the strict predicate is stable or unstable. It reports. It carries no threshold word such as
  "high" (fix 2e).
The report feeds OD-7 only. A reading with few refits per seed is reported as such. Its P1 status is OD-10 (section 9.1).

## 6. Placement constants and stacking (O3)

6.1 Declared, not measured. The default path calls the labelled-placement function itself with roles None, region the literal "cortex", and
today's seed, (seed times 1,000,003) plus the count of units before the fit (verdict O3 item 1, neurogenesis_engine.py 733, HYPOTHESIS until
re-read). It does not reuse the taught admission, whose seed block and role derivation differ (growth_loop.py 446-448, 459). Depth, layer and
sign therefore stay as today's draw. The site, centre and density are DECLARED assignments, not per-unit tissue measurements; no source for
"where error builds up" exists yet (design, section 2).

6.2 Burned ids. Ids are drawn for the whole batch the fit added, before the prune, as today's call is. Units pruned in the same refit are
never born, so the id sequence has gaps, and the disc radius is computed from the pre-prune count, so the declared density describes the added
batch, not the adopted one (verdict O3 item 1).

6.3 Stacking is DISCLOSED, not engineered away. Every batch is placed around the same fixed centre with a radius from that batch's count
alone. After k equal batches at one centre the local density is k times the declared density (hand-computed by the verdict's debaters from
placement.py 525, carried here, not run). The taught path stacks the same way (growth_loop.py 450-462). Birth rows are immortal, so this
disclosure must stand in the frozen version of this document BEFORE the first labelled batch reaches a durable lake. The position has no
consumer yet (design, section 2) (HYPOTHESIS: no consumer outside the gate's own check).

6.4 OD-2, the density VALUE. The only value found is a test fixture (FIXTURE_DENSITY = 2.7e4 in tests/test_unit_label_gate.py, line 19, carried
from the verdict). Nobody in the verdict round read G4 Part B's record. Options, stated neutrally:
* (a) Name G4 Part B's record as the owner of the value and read it before any production call site carries a density.
* (b) Declare a different value in a dated decision row with its derivation.
Tests may pass the fixture on throwaway homes only. No production call site may carry a density until the record that owns it is named. Under
the verdict's finding J6 no production call site exists before plan step T2, so this blocks T2, not commit 2.

6.5 No ninth label field and no new row kind for the placement rule now: a new row kind would add to the live writer set, which is the deferred
C7 choice (verdict O3 item 3).

## 7. Interim behaviour, restore, and scope

7.1 The rule is keyed on "a ledger is held", never on "is this the live home" (verdict O7). No ledger held: today's path, unchanged, units
counted as unlabelled, debt rows open, census red standing. Ledger held: labelled growth under the standing problem. No interim refusal is
built. The behaviour of the live Brain changes once, at plan step T2, which this document does not cover. Refusing default growth on the live
home remains an owner-typed option to be re-put when T2 is designed.
Disclosed conflict (fix 12): P4d's gate text (POLICIES 618, as read by the review) says an unlabeled unit is refused. Under O7 the None arm
keeps growing unlabelled units on every Brain until T2. This is an interim conflict with that text, stated here and not resolved by this
document.

7.2 Old units: option (a), legacy, now. A closed legacy count is owed (verdict O4). Recording it takes one lake row, which is a writer-set matter
(C7 choice). Therefore 7.2 needs a lake write and the C7 choice, and is NOT part of any run under this document. It is noted only because it
bounds the cost of growth in the interim. It is outside the standing problem's predicate and budget.

7.3 Scope limits. No claim here that the default NGSNN record already admits at the grown-code admit point (design 2c; it needs plan step T4).
GAP4 does not close T115. The two row-growth debt rows stay and the gate's report keeps stating that the sentence is false while they stand.
Commits 2 to 4 have no production caller until T2, so they are infrastructure under a dated P3 exemption naming T2 (verdict O5); whether that
touches the exemption ceiling is HYPOTHESIS (verdict). All runs are on throwaway homes. No live lake write, no daemon start, no landing, no
push, no brainstem edit. Any phrase in this document about "the real default stream" means a recorded copy of percepts on a throwaway home.

## 8. The constructed budget red, and the deletion rules

Two cases are kept apart (fix 3), because the P8 null-scale amendment (as described by the review, POLICIES 946-983) treats them differently.

Case (i), a criterion that cannot go red at all (P8 item 1). It is deleted, not weakened. The structural argument for why it cannot go red is
written down and checked: the argument owes its own check (amendment item 4, as described by the review).

Case (ii), a null on a measured attempt set. It is recorded as a NULL-RECORD line (0.1) with its scale. Deletion waits for one re-test at least
10x larger on the named axis. The pre-registration NAMES the axis and the attempt set before the run, so "on any stream tried" is not open-ended.
The axis is OD-12, open:
* (a) Units (capacity).
* (b) Ticks or buffer fill (stream length).
* (c) Seeds only, with the amendment's underpowered-null rule applying.
Not picked here. The attempt set for the budget red is fixed in the record before the run: the streams, the seeds, the buffer fill and the
inherited-unit count.

The budget red (red 7). Owed BEFORE the budget rule lands. Construct a turnover whose fit would add more units than the episode's new-transition
count, and observe the whole-batch refusal. The review's R2 replaces r1's earlier HYPOTHESIS about the buffer: with a full 1000-row buffer the
budget is 60 units while the fit's bound is 940 less the inherited units (all hand-computed, R2; buffer_cap from a code comment, constructor
default HYPOTHESIS). The attempt design therefore targets a buffer fill near full and an inherited-unit count below 880 (hand-computed), where
binding is possible in principle. Whether the fit grows past 60 before its own stop needs a run and is not claimed here.

Controls owed first (fix 2c). (1) A control that the post-fit whole-batch refusal fires at all: a test-only planted allowance below the batch
size, a control that is not the budget rule itself. If this control fails, the routing is HELD. (2) The written structural argument for why the
budget could not bind, if the red is not constructed, read against R2.

Readings:
* Red constructed and the refusal observed: the budget rule stands as written.
* Red not constructed on the pre-registered attempt set: a NULL-RECORD line. The budget FORM (new transitions per turnover) is a session
  invention and may be deleted once the re-test at 10x on the named axis also fails. The PAUSE itself (the budget criterion in P4d, POLICIES
  577-579 as read by the review) is an owner decision and is NOT deleted by this document. What a failed budget red removes is OD-13, open:
  * (a) The turnover form only; the owner's pause is kept and re-put to the owner.
  * (b) The pause criterion for the standing family, pending owner word.
  Not picked here.
The attempt log (streams, seeds, the unit count the fit wanted, the transition count) is part of the record. This red needs a run, so it is not
claimed by this document.

If the predicate has no reachable red AND green on the harness stream (case i, once the structural argument is written and checked), O2 (no
default growth until a problem is posed) becomes the live question for the default path; the verdict names it the fallback.

## 9. Sample size (P1)

Policy fields (docs/POLICIES.md, P1 amendment items 1 to 3 and its gate specification, as carried from r1): the measured SD the target comes
from, the effect the claim needs, the fixed-sample target at power .8 after the pre-registration's own multiplicity correction, the looks or
the one-shot reason, the spending function, the futility bound and the cap. Every field is stated below. No number is picked here.

Gate note (fix 7, from the review): sample_size_gate.py reads a one-shot line only if it states a reason of six words or more and is not
negated; it scans git-tracked repo files, so this ticket file is not gated until a copy lands under specs/**/evidence (HYPOTHESIS that it will
be gated then).

9.1 What is a statistical claim here and what is not.
* One-shot existence demonstrations (reds 1 to 7 as run, and the no-slot byte identity). These are deterministic behaviour checks on a seeded
  stream, not estimates. Under P1 item 3 a fixed count is permitted for a one-shot run with its power stated before data. The stated claim is
  existence on the recorded seed; it says nothing about how often. Power statement: none claimed beyond existence on the recorded seed(s); a
  non-reproduction on any further seed is reported, not discarded.
* The flip-rate report (section 5). The r1 text said both "descriptive, no alpha" and "multiplicity correction over up to 3 endpoints at power
  .8"; those two cannot both hold. r2 removes the contradiction by making the choice OD-10, open:
  * (a) A one-shot descriptive report with a precision target (a confidence-interval half-width) and no multiplicity correction. Alpha and
    power then do not apply; the target is the half-width (OD-4).
  * (b) A tested endpoint with alpha, power and a multiplicity correction. The endpoint count is then fixed by the arms and streams actually
    tested (hand-computed count: up to 3 if both arms and the default-stream copy are run), and the correction method is chosen with OD-3 to OD-5.
  Not picked here. Until OD-10 is decided, every row of 9.2 that depends on it is conditional on the option named in that row.
* No claim in this document compares the two arms' accuracy. If a later amendment adds such a comparison, it owes its own section here.

9.2 Field table.
| P1 field | state in this draft |
|---|---|
| measured SD the target comes from | OPEN (OD-3). Policy allows a prior run's paired SD or a pre-registered pilot. No such SD was read in any file and no pilot mean is used. Options: (a) a prior run's paired SD of consecutive held-out accuracies, if a lane names the file; (b) a pre-registered pilot, itself pre-registered, its SD only (never its mean) carried here; (c) for the one-shot checks, no SD, with the reason stated in 9.1. |
| effect or precision target | OPEN (OD-4). Under OD-10 (a): the largest confidence-interval half-width on the flip rate that still lets OD-7 be decided. Under OD-10 (b): the effect the claim needs, per endpoint (for example a flip-rate difference between arms, if a comparison is later added). No value chosen. |
| fixed-sample target at power .8, after multiplicity correction | OPEN. Applies only under OD-10 (b); cannot be computed until OD-3 and OD-4 exist. Under OD-10 (a) the target is the sample size that achieves the half-width. |
| looks, or the one-shot reason | OPEN (OD-5) for the flip-rate report; one-shot for the existence checks, reason given in 9.1. Options for the flip-rate report: (a) one-shot fixed count with the target stated before data; (b) sequential in named seed blocks. |
| spending function | OPEN (OD-5). The policy's worked example is a Lan-DeMets O'Brien-Fleming boundary; the policy marks that mechanic as a disclosed session derivation, not the owner's words. Not chosen here. Not needed under a one-shot count. |
| futility bound | OPEN (OD-5). Policy requires it non-binding, taken only at a look whose minimum detectable effect, computed from the pre-registered SD at the design alpha, is at or below the claimed effect. Not chosen here. |
| cap | OPEN (OD-5). Policy defines it as the fixed-sample target times the design's inflation factor, so power at the cap is at least .8. Cannot be computed until the target exists. |
| seed set or block size | OPEN (OD-8). Seeds come from the measured variance by power, never "8 seeds" by habit (owner, 2026-10-23, as recorded in project memory). |
| simulation guard | OWED. Policy requires a planted null and a planted effect of the claimed size run through the boundaries before the campaign. Not done: nothing was run. |
| futility or cap without crossing | Reported as the minimum detectable effect at the count reached, never as a null by itself (policy). INCONCLUSIVE unless that effect is at or below the claimed one. |

9.3 Honesty guard restated. No look may be added after data without a dated, pre-data amendment; seeds added after an unregistered look void
the reading. The pre-registered disposition of a null here is a causal claim in the sense of the project's rule: each row of section 10 now names
the instrument control owed BEFORE the run. If that control fails, the null impugns the stream or the plumbing, not the named cause, and the
routing is HELD.

## 10. Dispositions (what each outcome means, stated before data) with the positive control each owes (fix 2)

| observation | the cause the disposition names | control owed BEFORE the run | disposition |
|---|---|---|---|
| reds 1 and 2 both observed | none (positive result) | the controls in the next row | the predicate has a reachable red and green; steps 2 onward may proceed once OD-1 is decided |
| only one of the two readings is reachable | the predicate | an instrument control showing the harness can produce a held-out accuracy above both floors AND one at or below them, independent of the predicate (for example a stream with a planted deterministic next category, and the same stream with the category labels shuffled), plus a check that the slot reads the floors row matched by tick (a planted floors row). If a control fails, the null impugns the stream or the plumbing and the deletion routing is HELD | NULL-RECORD (0.1); deletion only under section 8 (case i with a checked structural argument, or case ii after the 10x re-test); O2 returns to the owner only after that |
| after a solved refusal a later below-floor refit does not grow | the measurement-only branch | a control that a refused refit with a retained model appends exactly one trajectory row (length check), separate from the re-grow outcome; and a stated non-stationary stream (OD-14) so the stream did drop | the measurement-only branch is broken; fix before anything else (weld-shut red). If the stream never dropped, the reading is HELD, not a broken branch |
| budget red cannot be constructed | the budget's inability to bind | the post-fit whole-batch refusal fires at all (test-only planted allowance below the batch size, not the budget rule itself), and the written structural argument read against R2 | NULL-RECORD with scale (OD-12 axis); the turnover form may be deleted after the 10x re-test; the owner's pause is not deleted here (OD-13). If the refusal control fails, routing is HELD |
| the flip rate in either arm | none: report-only | none owed (nothing is claimed) | reported only; feeds OD-7; no margin is added by this document. No threshold word is registered |
| the restart pair still skips (parent grows nothing) | the parent's lack of growth | confirm the restart pair runs on the path the arm grows through: the None-arm (unlabelled) path now, the labelled path only at T2 (section 4) | the pair on the None-arm path owes its own growth-reaching arm before commit 3 lands (design, section 6); the labelled restart waits for T2 |

## 11. Freezing conditions (this file is UNFROZEN)

Not frozen until: (1) a 3-lens review panel has read this r2 (the fold is unreviewed); (2) OD-1 has a decision row; (3) OD-3 to OD-5, OD-8 and
OD-10 are filled or the existence-only scope of 9.1 is accepted in writing; (4) OD-6 and OD-14 have a named parameter source and OD-12 names its
axis; (5) a reviewer has re-read the int3 source lines still carried as HYPOTHESIS (the review re-read R1 to R3 only); (6) OD-9, OD-11 and OD-13
have a recorded choice. The commit-3 pause and the standing-problem opening rule wait on this freeze. Build order steps 2 to 5 of the verdict
(slot, encoder in birth rows, own opening rule, labelled admission) are not gated by the numbers here, only by the verdict's own conditions.

## 12. Not verified by this document

The plan MERGE-PLAN-research-1016-DESIGN.md (absent at its named path per the verdict, so every statement about T2 to T6, O-B and D-1 is as quoted
in the design); the constructor default of buffer_cap; neurogenesis_engine.py after line 740 (where a growth refit appends its trajectory row);
marginal_holdout's body; GrowthStop._decide; the restart tests; G4 Part B's record; the GAP4 lane worktree; reconcile_batches and
taught_problems.budget; whether trajectory and baselines stay index-aligned after a restore (OD-9); the harness stream's parameters; whether a
live experiment depends on default growth on its home (campaign folders were not opened, by rule).

## 13. Change log, r1 to r2

| fix | section changed in r2 |
|---|---|
| 1. UNSOLVED arm vacuous | 1.1 (last bullet), 4 red 1 (retained model, previous accuracy at or below larger floor, row recorded, by-construction case reported separately) |
| 2a. predicate disposition control | 10 (row 2), 9.3 |
| 2b. weld-shut control and stream | 4 red 3 and OD-14, 10 (row 3) |
| 2c. budget control and structural argument | 8 (controls owed first), 10 (row 4) |
| 2d. restart pair control | 4 (restart pair scope), 10 (row 6) |
| 2e. remove "high" | 5, 10 (row 5: report-only, no threshold word) |
| 3. deletion language and P8 null-scale amendment | 8 (cases i and ii, axis and attempt set named, OD-12, pause is the owner's, OD-13), 10 |
| 4. NULL-RECORD format | new 0.1 |
| 5. missing reds | 3.3, 4 reds 4 and 5 (5a to 5d) |
| 6. budget versus P4d, persistence | new 3.9 and OD-11 |
| 7. section 9 inconsistency, gate note | 9 (gate note), 9.1 (OD-10), 9.2 (rows made conditional) |
| 8. restart pair scope | 4 (restart pair scope) |
| 9. live-lake wording | 7.2, 7.3, 4 OD-6 (c), 5 |
| 10. never-grown refusal | 1.3 (new last bullet), 4 red 4 trace |
| 11. tick matching with no match | new 1.5 and OD-9 |
| 12. interim conflict with P4d gate text | 7.1 (disclosed conflict) |
| 13. budget-red HYPOTHESIS replaced by R2 | 0 (R2), 8 (budget red) |
| OD-1 to OD-8 | carried unchanged in substance; OD-3, OD-4 re-pointed to 9.2; OD-6 (c) reworded per fix 9 |
| OD-9 to OD-14 | added from the review, options stated neutrally, none picked: 1.5, 9.1, 3.9, 8, 8, 4 |
