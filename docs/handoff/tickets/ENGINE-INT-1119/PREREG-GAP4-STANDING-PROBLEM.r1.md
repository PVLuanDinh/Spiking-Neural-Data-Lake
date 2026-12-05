# PREREG-GAP4-STANDING-PROBLEM.r1 -- pre-registration of the percept standing problem

STATUS: DRAFT. UNFROZEN. REVIEW OWED (a 3-lens panel before this is frozen, per the per-arc rhythm; nothing here has been reviewed).
Date: 2026-11-29. Written by lane prereg (read-only planning lane; document only).
Nothing was run: no python, pytest, git or shell, no REPL arithmetic. Every number below that is not quoted from a file is
tagged (hand-computed). A fact I did not read in a named file is tagged HYPOTHESIS. No pilot mean is used anywhere. No arm is
called inferior or harmful: the two arms below are conditions, not a ranking.

Sources read in full or in part: DEBATE-GAP4-O1O7-VERDICT-fable.md (read in full; "the verdict" below),
DESIGN-GAP4-DEFAULT-LABELS.r3.b961214a4c5c.md (read in full; "the design"), docs/POLICIES.md sections P1, P1 amendment
(sample size) and the P4d lines on the solved predicate and the pause (lines 142-205, 570-580, 924-935), and
ENGINE-REMAINING-1129.md rows ARB and GAP4. Line numbers in the verdict refer to the int3 worktree at stated head 679990d3; I did
not re-read that source, so every source line cite below is carried from the verdict and is HYPOTHESIS until a reviewer re-reads it.

This file freezes nothing and authorizes no code. It writes down what the verdict ruled, so that the predicate, the budget rule and
the reachable reds exist in a dated document BEFORE any source commit (verdict BUILD ORDER step 1, P8 item 1).

## 0. What is ruled, what is open

RULED by the verdict (carried verbatim in substance):
* O1 YES: a standing problem percept.next_category with a pre-registered solved predicate (section 1).
* O2 NO: the strict reading (no default growth until a problem is posed) is refused; it stays the named fallback (section 8).
* O3 YES, declared placement constants, stacking disclosed (section 6). The density VALUE is not approved.
* O6 direction: units, per-episode budget equal to new transitions in the opening turnover, post-fit whole-batch refusal,
  births and spend count adopted units, own opening rule in the Ledger (section 3). Confidence in O6 is low (the verdict says so).
* O7: the rule is keyed on "a ledger is held", no interim refusal is built (section 7).

OPEN DECISIONS (named, options stated neutrally, no number picked here). Index; each is stated where it arises.
| id | decision | section |
|---|---|---|
| OD-1 | k_max for the standing family (owner-tagged value 3 in the code) | 3.4 |
| OD-2 | the density value and declared site for the first labelled batch | 6 |
| OD-3 | the source of the measured SD for the sample-size target | 9 |
| OD-4 | the effect the claim needs, per endpoint | 9 |
| OD-5 | the looks, spending function, futility bound and cap | 9 |
| OD-6 | the harness stream parameters that realise the UNSOLVED and SOLVED arms | 4 |
| OD-7 | whether any margin enters the predicate, and in what derived form | 1.4 |
| OD-8 | the seed set or sequential block size for the flip-rate report | 9 |

## 1. The predicate (O1)

### 1.1 Statement

Standing problem id: percept.next_category (the design's example id; the final id string is part of the commit that opens it).

At a refit decision point, the standing problem reads SOLVED if and only if:

    the held-out accuracy of the PREVIOUS refit (the last trajectory row)
    is STRICTLY ABOVE
    the larger of that SAME refit's two floors (the majority-class floor and the persistence floor).

* The floor row is matched BY TICK to the trajectory row, not by list position. Both rows carry ticks (verdict O1 item 1; HYPOTHESIS
  until re-read at neurogenesis_engine.py near lines 655 and 682).
* "Larger of the two floors" is adopted over the design's persistence-only floor (verdict O1 reasoning): answering the majority class
  would otherwise count as solved, a weaker claim than the engine can already check from the same rows.
* Like for like: previous row against previous row. The consult precedes the fit and moves no counter.
* The instrument is the refit's held-out slice. The live counters (live accuracy, live persistence) are NOT used: they start at 0 in
  the constructor (verdict O1, citing neurogenesis_engine.py 433-434).
* A never-grown engine has no model and therefore no score. The predicate reads UNSOLVED by construction for it, and the budget and the
  label still apply to its first batch (verdict O1 item 3).

### 1.2 The ledger state stays OPEN for life

No row may write SOLVED for the standing problem. That covers set_state and also record_attempt(solved=True) (verdict O1 item 2,
growth_loop.py 204-207, HYPOTHESIS until re-read). The solved predicate is evaluated each refit and gates growth; it is never
persisted as a closing state. A problem that can be closed by a row would also feed the shared baseline (which reads SOLVED problems
only) and corrupt the taught family's currency (verdict J3).

### 1.3 Where it is asked

* The verdict is GrowthStop.should_grow_problem (the one stop rule), fed by observe_problem every refit. It is asked from a new
  admission slot in the engine's refit, not only from the existing growth_gate consult, because that consult is skipped for a
  never-grown engine (verdict 0.1 and O1 item 3).
* The floors are read by the object that holds the engine (PerceptProblem). The growth_gate callable keeps its one-argument signature.
* The slot is asked TWICE per refit: before the fit, for the predicate (a solved problem then costs no fit); and after the fit and
  prune, for the budget and the labels (the batch size exists only then). (O1 item 5)
* A refit refused at either point still takes the measurement-only branch: it scores the retained model on the fresh slice and appends the
  trajectory row. Without this the last row never changes, the predicate reads solved for ever and the pause welds itself shut
  (the failure the engine's own comment on the region key names; O1 item 6).

### 1.4 No margin in the first build (OD-7)

No margin constant is added. A margin would arbitrate behaviour and so falls under P1; no derivation exists yet (verdict O1). The
pre-registration instead reports the flip rate (section 5).
OD-7, options stated neutrally:
* (a) No margin, ever, if the flip-rate report shows the strict predicate behaves without chatter at the pre-registered precision.
* (b) A margin derived from the instrument's own measured variance (for example from the spread of consecutive held-out accuracies),
  entered only by a dated amendment that carries its own Sample size (P1) section.
* (c) Hysteresis (separate enter and leave conditions) derived the same way.
This document chooses none. The choice, if any, follows the flip-rate result and belongs to a later amendment.

## 2. What the predicate does and does not claim (disclosures owed before the first labelled batch reaches a durable lake)

2.1 Held-out is per refit only. "Scored on data the growth did not fit" holds for one refit at a time. Inherited units are seeded from
earlier fits and the held-out rows are scattered through the stream (verdict O1, citing neurogenesis_engine.py 612-614 and 712-715,
HYPOTHESIS until re-read), so a row held out now may have trained an earlier unit. The solved reading is therefore not a claim about
data the whole lineage never saw. It is a claim about data this refit's fit never saw.

2.2 The predicate is a gate on growth, not a measure of improvement. A solved reading says the retained model beat both floors on one
slice. It does not say growth helped, and an unsolved reading does not say growth will help. Labels are provenance (design, section 7).

2.3 The standing problem id does not make the default path a taught problem. The stream is the brain's own percepts; no task was posed
(design, section 2).

2.4 The held-out slice is small and noisy per refit. How small is not stated in a file I read, so no size is claimed here (HYPOTHESIS).

## 3. The budget rule (O6 items 1 to 5)

3.1 Denomination: units, counted by the ledger. Not BudgetValues.first (52), which is the taught text encoder's width (verdict O6 item 1).

3.2 Budget per episode: the number of NEW buffered percept transitions in the turnover that opened the episode (verdict O6 item 2).
This carries no free constant and extends the bound the fit already uses (units at most training rows; verdict J1, ng_snn.py 525,
HYPOTHESIS until re-read). It is adopted over "beta times the median of own past spends" because beta is None (growth_loop.py 79) and
choosing one would be a constant with no derivation.

3.3 Turnover: an episode opens when at least refit_holdout(n) new transitions have arrived (verdict O6 item 3, ng_snn.py 149-152,
HYPOTHESIS until re-read) AND the predicate reads unsolved. A turnover while the predicate reads solved draws no budget.

3.4 k_max (OD-1, OPEN). The ledger's new_teaching draws at most k_max budgets per problem lifetime, with k_max = 3 in the code and an
owner tag ("O2", growth_loop.py 80; HYPOTHESIS until re-read). With turnover renewal, default growth would end at the third draw
(hand-computed from k_max = 3: three budgets). The verdict recommends that the standing family is NOT bound by k_max and is bounded by
the turnover rule, the predicate, the region stop and the prune, but it also says this amends a pre-registered owner value, needs its
own decision row before commit 3, and is not settled.
Options, stated neutrally:
* (a) Keep k_max as is for the standing family. Consequence: default growth ends permanently after the third budget unless a new
  teaching episode is posed; the problem stays OPEN and reports UNSOLVED at the limit.
* (b) Exempt the standing family from k_max and rely on the other four bounds the verdict lists. Consequence: an owner-tagged value is
  amended for one family; the amendment needs a dated decision row.
* (c) A different bound for the standing family that is itself derived (for example from the lake's measured growth per night). Consequence:
  a new derivation owing its own Sample size (P1) section.
No option is picked here. Commit 3 and the pause (build order step 6) are blocked until the decision row exists.

3.5 The check runs AFTER the fit, in the slot. A batch that would cross the budget is refused whole (growth_stop.py 194-195, HYPOTHESIS
until re-read). Feeding a cap in advance is not available: the engine's l_max defaults to None on the default brain (verdict J1).

3.6 Spend and births count the same set: the units ADOPTED. Birth rows are written for survivors of the refit's own prune only, before the
model is adopted, so that unsettled (births minus charged spend) stays consistent (verdict O6 item 5).

3.7 The standing family opens through its own rule in the Ledger, not through the shared baseline and not through open_problem as it
stands: that path takes a named refusal when a SOLVED taught problem exists while beta is None, and checks the budget against n_codes,
which the percept path does not have (verdict J3 and O6 item 6).

3.8 Birth rows carry the caller's encoder, not the text-encoder literal. A percept unit journaled under "text_features n_in=52" would be
recorded as a unit of the taught text encoder in an immortal row (verdict J2). Whether a percept unit has an honest value for every
field the birth row requires (w_in, threshold, window, sign, out) is NOT established; the window is the doubtful one (HYPOTHESIS: a percept
unit has none). If it has none, the build must say so rather than invent one.

## 4. The two arms (P8 item 1, reachable red) -- OD-6 open

The predicate and the pause each owe a demonstration that both outcomes are reachable on the harness stream (SyntheticPerceptStream,
named in the design, section 5). If either outcome cannot be reached, the criterion has no reachable red and is DELETED, not weakened
(POLICIES lines 929-931). Then the question returns to the owner as O2 for the default path (section 8).

UNSOLVED arm. A stream and seed on which the predicate reads UNSOLVED at one or more refits, and the engine then grows at least one unit.
Expected observation: units grow, are labelled, are journaled, and the pinned restart test reaches its growth arm instead of skipping.
SOLVED arm. A stream and seed on which the predicate reads SOLVED at one or more refits. Expected observation: the engine refuses growth at
the pre-fit ask, costs no fit, still appends its measurement-only trajectory row, and grows no unit.
Re-grow arm (the weld-shut red). After a refusal in the SOLVED arm, a later refit whose previous held-out accuracy is not above the larger
floor must grow again. This red fails if refusal froze the last trajectory row.

Both arms are conditions on the stream, not rankings of anything. The stream parameters that realise each arm are OD-6:
* (a) Parameters chosen by hand and recorded with the run that shows both readings occur.
* (b) Parameters swept over a pre-registered grid and the cells where each reading occurs reported.
* (c) Real brain percepts only, with no synthetic stream, accepting that either arm may not occur.
Not picked here. I did not read the stream's parameters, so I state none (HYPOTHESIS that it has tunable difficulty).

Controls (not the method itself):
* No-slot control: an engine with no slot attribute is byte-identical to today (verdict O7, build step 2; tests/test_grower.py byte-identity
  tests, named in the verdict).
* Bypass red (first buildable commit): a never-grown engine given a refusing slot must grow nothing. On base it grows, because the gate
  consult needs an existing model (verdict O1 first commit). It is a behaviour failure on base, not a TypeError, since the slot is an
  attribute set after construction (like transition_sink).

## 5. Flip-rate report

For BOTH arms, and for the real default stream if one is run, report how often the predicate changes reading between consecutive refits:
* the count of refits, the count of refits that read solved, the count of consecutive-refit changes (solved to unsolved and unsolved to
  solved separately), reported per seed and pooled;
* the report states the held-out slice size per refit, taken from the run, not assumed;
* it does not pick a margin and does not claim the strict predicate is stable or unstable. It reports.
The report feeds OD-7 only. A reading with few refits per seed is reported as such.

## 6. Placement constants and stacking (O3)

6.1 Declared, not measured. The default path calls the labelled-placement function itself with roles None, region the literal "cortex",
and today's seed, (seed times 1,000,003) plus the count of units before the fit (verdict O3 item 1, neurogenesis_engine.py 733,
HYPOTHESIS until re-read). It does not reuse the taught admission, whose seed block and role derivation differ (growth_loop.py 446-448,
459). Depth, layer and sign therefore stay as today's draw. The site, centre and density are DECLARED assignments, not per-unit tissue
measurements; no source for "where error builds up" exists yet (design, section 2).

6.2 Burned ids. Ids are drawn for the whole batch the fit added, before the prune, as today's call is. Units pruned in the same refit are
never born, so the id sequence has gaps, and the disc radius is computed from the pre-prune count, so the declared density describes the
added batch, not the adopted one (verdict O3 item 1).

6.3 Stacking is DISCLOSED, not engineered away. Every batch is placed around the same fixed centre with a radius from that batch's count
alone. After k equal batches at one centre the local density is k times the declared density (hand-computed by the verdict's debaters from
placement.py 525, carried here as (hand-computed, from the verdict; not run). The taught path stacks the same way (growth_loop.py 450-462).
Birth rows are immortal, so this disclosure must stand in the frozen version of this document BEFORE the first labelled batch reaches a
durable lake. The position has no consumer yet (design, section 2), so no behaviour reads it today (HYPOTHESIS: no consumer outside the
gate's own check).

6.4 OD-2, the density VALUE. The only value found is a test fixture (FIXTURE_DENSITY = 2.7e4 in tests/test_unit_label_gate.py, line 19,
carried from the verdict). Nobody in the verdict round read G4 Part B's record. Options, stated neutrally:
* (a) Name G4 Part B's record as the owner of the value and read it before any production call site carries a density.
* (b) Declare a different value in a dated decision row with its derivation.
Tests may pass the fixture on throwaway homes only. No production call site may carry a density until the record that owns it is named.
Under the verdict's finding J6 no production call site exists before plan step T2, so this blocks T2, not commit 2.

6.5 No ninth label field and no new row kind for the placement rule now: a new row kind would add to the live writer set, which is the
deferred C7 choice (verdict O3 item 3).

## 7. Interim behaviour, restore, and scope

7.1 The rule is keyed on "a ledger is held", never on "is this the live home" (verdict O7). No ledger held: today's path, unchanged, units
counted as unlabelled, debt rows open, census red standing. Ledger held: labelled growth under the standing problem. No interim refusal is
built. The behaviour of the live Brain changes once, at plan step T2, which this document does not cover. Refusing default growth on the
live home remains an owner-typed option to be re-put when T2 is designed.

7.2 Old units: option (a), legacy, now. A closed legacy count is owed, recorded at the first labelled save on a given lake and built and
counted before the segment's last open debt key retires (verdict O4). This is outside the standing problem's predicate and budget and is
noted only because it bounds the cost of growth in the interim.

7.3 Scope limits. No claim here that the default NGSNN record already admits at the grown-code admit point (design 2c; it needs plan step T4).
GAP4 does not close T115. The two row-growth debt rows stay and the gate's report keeps stating that the sentence is false while they stand.
Commits 2 to 4 have no production caller until T2, so they are infrastructure under a dated P3 exemption naming T2 (verdict O5); whether that
touches the exemption ceiling is HYPOTHESIS (verdict).
All runs are on throwaway homes. No live lake write, no daemon start, no landing, no push, no brainstem edit.

## 8. The constructed budget red, and the deletion rule

Owed BEFORE the budget rule lands (POLICIES 929-931). Construct a turnover whose fit would add more units than the episode's new-transition
count, and observe the whole-batch refusal. Both verdict debaters doubt the budget can bind, because units are bounded by training rows,
and the training buffer holds more than the new transitions of one turnover only if old transitions remain in it (HYPOTHESIS: the buffer
retains older rows; not read in a file). Reading of the outcomes:
* Red constructed and the refusal observed: the budget rule stands as written.
* Red cannot be constructed on any stream tried: the budget is DELETED as a criterion and the matter returns to the owner. It is not
  loosened to make it fire.
The attempt log (streams, seeds, the unit count the fit wanted, the transition count) is part of the record. This red needs a run, so it is
not claimed by this document.

If the predicate has no reachable red AND green on the harness stream, O2 (no default growth until a problem is posed) becomes the live
question for the default path; the verdict names it the fallback.

## 9. Sample size (P1)

Policy fields (docs/POLICIES.md, P1 amendment items 1 to 3 and its gate specification): the measured SD the target comes from, the effect
the claim needs, the fixed-sample target at power .8 after the pre-registration's own multiplicity correction, the looks or the one-shot
reason, the spending function, the futility bound and the cap. Every field is stated below. No number is picked here.

9.1 What is a statistical claim here and what is not.
* One-shot existence demonstrations (the UNSOLVED arm grows, the SOLVED arm refuses, the weld-shut red, the bypass red, the constructed
  budget red, the no-slot byte identity). These are deterministic behaviour checks on a seeded stream, not estimates. Under P1 item 3 a
  fixed count is permitted for a one-shot run with its power stated before data. The stated claim is existence on the recorded seed; it says
  nothing about how often. Power statement: none claimed beyond existence on the recorded seed(s); a non-reproduction on any further seed is
  reported, not discarded.
* The flip-rate report (section 5). This estimates a rate over refits and is the one place a seed count matters. It is descriptive, with no
  hypothesis test and no arm comparison, so it carries no alpha. Its precision target is OD-4 below.
* No claim in this document compares the two arms' accuracy. If a later amendment adds such a comparison, it owes its own section here.

9.2 Field table.
| P1 field | state in this draft |
|---|---|
| measured SD the target comes from | OPEN (OD-3). Policy allows a prior run's paired SD or a pre-registered pilot. I read no such SD in any file and use no pilot mean. Options: (a) a prior run's paired SD of consecutive held-out accuracies, if a lane names the file; (b) a pre-registered pilot, itself pre-registered and its SD only (never its mean) carried here; (c) for the one-shot checks, no SD, with the reason stated in 9.1. |
| effect the claim needs | OPEN (OD-4). For the flip-rate report, the options are (a) the largest half-width of a confidence interval on the flip rate that still lets OD-7 be decided; (b) a flip rate difference between arms, if a comparison is later added. Neither value is chosen here. |
| fixed-sample target at power .8, after multiplicity correction | OPEN. It cannot be computed until OD-3 and OD-4 exist. The number of endpoints needing correction is: flip rate in the UNSOLVED arm, flip rate in the SOLVED arm, and (if run) the default stream, which is up to 3 (hand-computed count), so the correction is over at most 3 endpoints; the correction method is not chosen here. |
| looks, or the one-shot reason | OPEN (OD-5) for the flip-rate report; one-shot for the existence checks, reason given in 9.1. Options for the flip-rate report: (a) one-shot fixed count with power stated before data; (b) sequential in named seed blocks. |
| spending function | OPEN (OD-5). The policy's worked example is a Lan-DeMets O'Brien-Fleming boundary; the policy marks that mechanic as a disclosed session derivation, not the owner's words. Not chosen here. Not needed under 9.2 option (a). |
| futility bound | OPEN (OD-5). Policy requires it non-binding, taken only at a look whose minimum detectable effect, computed from the pre-registered SD at the design alpha, is at or below the claimed effect. Not chosen here. |
| cap | OPEN (OD-5). Policy defines it as the fixed-sample target times the design's inflation factor, so power at the cap is at least .8. Cannot be computed until the target exists. |
| seed set or block size | OPEN (OD-8). Seeds come from the measured variance by power, never "8 seeds" by habit (owner, 2026-10-23, as recorded in project memory). |
| simulation guard | OWED. Policy requires a planted null and a planted effect of the claimed size run through the boundaries before the campaign. Not done: nothing was run. |
| futility or cap without crossing | Reported as the minimum detectable effect at the count reached, never as a null by itself (policy). INCONCLUSIVE unless that effect is at or below the claimed one. |

9.3 Honesty guard restated. No look may be added after data without a dated, pre-data amendment; seeds added after an unregistered look void
the reading. The pre-registered disposition of a null here is a causal claim in the sense of the project's rule: if a null fires, hold its
routing and test whether the null impugns the instrument first (the held-out slice, the floor row matching by tick), before any claim about
the standing problem.

## 10. Dispositions (what each outcome means, stated before data)

| observation | disposition |
|---|---|
| UNSOLVED arm grows and SOLVED arm refuses on the harness stream | the predicate has a reachable red and green; steps 2 onward may proceed once OD-1 is decided |
| only one of the two readings is reachable | the predicate is deleted as a criterion; O2 returns to the owner (section 8) |
| after a solved refusal a later below-floor refit does not grow | the measurement-only branch is broken; fix before anything else (weld-shut red) |
| budget red cannot be constructed | budget deleted as a criterion; returns to the owner |
| flip rate high in either arm | reported only; feeds OD-7; no margin is added by this document |
| the restart pair still skips (parent grows nothing) | the labelled-restart pair owes its own growth-reaching arm before commit 3 lands (design, section 6) |

## 11. Freezing conditions (this file is UNFROZEN)

Not frozen until: (1) a 3-lens review panel has read this document; (2) OD-1 has a decision row; (3) OD-3 to OD-5 and OD-8 are filled or
the existence-only scope of 9.1 is accepted in writing; (4) OD-6 has a named parameter source; (5) a reviewer has re-read the int3 source
lines carried here as HYPOTHESIS. The commit-3 pause and the standing-problem opening rule wait on this freeze. Build order steps 2 to 5 of
the verdict (slot, encoder in birth rows, own opening rule, labelled admission) are not gated by the numbers here, only by the verdict's own
conditions.

## 12. Not verified by this document

The plan MERGE-PLAN-research-1016-DESIGN.md (absent at its named path per the verdict, so every statement about T2 to T6, O-B and D-1 is as
quoted in the design); both review files; reconcile_batches, taught_problems.budget, marginal_holdout and GrowthStop._decide (unread by the
verdict); whether trajectory and baselines stay index-aligned after a restore; the harness stream's parameters; whether a live experiment
depends on default growth on its home (the verdict was barred from the campaign folders; so was this lane).
