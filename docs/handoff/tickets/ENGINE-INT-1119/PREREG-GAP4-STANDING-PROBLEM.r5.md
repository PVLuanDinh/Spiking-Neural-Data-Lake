# PREREG-GAP4-STANDING-PROBLEM.r5 -- pre-registration of the percept standing problem

STATUS: DRAFT. UNFROZEN. This is r5: r4 with ONLY the conditions of the three r4 confirm files folded (PANEL-CONFIRM-GAP4-r4-stats-opus.md, PANEL-CONFIRM-GAP4-r4-method-opus.md, PANEL-CONFIRM-GAP4-r4-code-opus.md, same folder); every other line is r4 byte for byte, and the r4 header lines below are r4's own history. Where a condition exposed two rules for one thing, nothing was picked: it is a named PANEL CONFLICT (PC-3 is new; PC-1 and PC-2 are kept and gained the confirm-pass positions). The change log is section 16 (condition id, line before, line after); every item still open before a freeze is section 17. The r5 fold is itself unreviewed; a confirm pass on r5 is owed. (r4 status, kept: 3-lens panel CONFIRM was owed on r4; the r4 fold was itself unreviewed.)
This is r4: r3 with every blocking finding and every condition of the three r3 panel files answered, in place (section 15 is the finding-by-finding table).
The three panel files (same folder): PANEL-PREREG-GAP4-r3-stats-opus.md (B1 to B6, C1 to C10), PANEL-PREREG-GAP4-r3-method-opus.md (findings 1 to 19), PANEL-PREREG-GAP4-r3-code-opus.md (F1 to F13, rulings i to iii, D).
r1, r2 and r3 are untouched. Section numbers of r3 are kept, so every earlier reference still holds. New material is in section A, 3.3a, 3.5a, 8.4, 8.5 and 15.
Date: 2026-11-29. Written by lane gap4-prereg-r4 (read-only planning lane; document only). Nothing was run: no python, pytest, git or shell, no REPL arithmetic, no *.jsonl file opened, no campaign folder opened.
Every number below is quoted from a file or tagged (hand-computed) with whose hand. A fact not read in a named file is tagged HYPOTHESIS. No pilot mean is used anywhere. No arm is called inferior or harmful: the arms are conditions, not a ranking.
This lane re-read the int3 source (worktree D:\AI-project\lanes\sndl-int3-1101, READ ONLY, head HYPOTHESIS 679990d3, no git run) for every code claim it changed. Lines this lane read itself, by file:
neurogenesis_engine.py 384-396, 525-540, 562-587, 588-600, 636-760, 1000-1005, 1035-1038; ng_snn.py 148-153, 340-372, 420-428, 523-529; growth_stop.py 195-205; growth_loop.py 76-82, 186-212, 256-274, 930-934, 1230-1238;
engine/brain.py 1568-1580; gates/null_scale_gate.py 8-19 and 60-63; docs/POLICIES.md (int3 copy) 575-579, 598-601, 952-958, 960-970, 978-983; dormancy_gate.py and tools/region_charge_floor.json by keyword search only.
Also read: the three panel files and r3 in full; DEBATE-GAP4-OD-VERDICT-fable.md lines 88-100, 138-146, 192-200, 396-435; ENGINE-REMAINING-1129.md GAP4 rows (the open-work table).
A line of source cited below that is not in the list above is carried from a panel or from the OD verdict and is tagged "carried". This file freezes nothing and authorizes no code. The rulings of the OD verdict stay READING UNTIL FROZEN; they are not decision rows.

## A. How r4 was folded, and the entries that need a debate

A.1 Rules this fold followed. (1) Where all panels that spoke agree, their fix is folded in place. (2) Where a panel fix departs from a ruling of the OD verdict, the fix is folded and the departure is named in A.3 so the judge or a debate can reverse it. (3) Where two panels conflict, nothing is picked: the entry is in A.2 (PANEL CONFLICT, both positions) and the text it touches says "per PC-n" and writes only the common ground. (4) Where a fix needs a number or a choice no file gives, a named OPEN field is left (A.4), options stated neutrally, nothing invented and nothing taken from any pilot mean. (5) Every code claim changed was re-read in int3 (file:line given where it is used).

### A.2 PANEL CONFLICT entries (for a debate; r4 picks neither side)

PANEL CONFLICT PC-1. The unit in which "chances" are counted, and whether a units axis is open (touches 0.1, 8.1, 8.2, 8.3, 10).
- Stats panel (C1): count chances in effectively independent units, M_eff = seeds times turnovers, as the DEFINITION for both criteria, not a remark. The 10x re-test may reach 10 times M_eff by more seeds, a longer horizon, or both, if endpoint, bar and control stay the same. A peak grid never counts as the re-test. For the budget, chances are a rare-event count on a fixed stream.
- Method panel (findings 2 and 13): record the axis as ticks, because RETEST-RECORD takes axis=units or axis=ticks only (null_scale_gate.py:17, re-read). Measure the 10x in M_indep = seeds times post-fill turnovers, for both criteria, not in raw refits. A units dial, buffer_cap, changes the bar (r3's own reason, kept by this panel).
- Code panel (section D): predicate, the count of refits with a retained model on a longer stream is in effect the ticks axis: confirmed. Budget: count only ELIGIBLE chances, meaning post-first episodes in which the fit's room, net of prune churn, could exceed the remaining allowance at some refit; the re-test must reach 10 times eligible chances, not 10 times ticks. r3's reason against buffer_cap is called a wrong code reading: refit_holdout(n) is min(60, n // 3), so the allowance stays 60 for every n of 180 or more and a larger buffer changes the fit's room, not the bar; a units axis is then the amendment's literal axis, and the NULL-RECORD should name buffer_cap as the alternative.
- This lane's check of the one fact the dispute leans on: ng_snn.py:152 reads min(60, n // 3) (re-read); n // 3 is at least 60 exactly when n is at least 180 (hand-computed, this lane). So the allowance, as refit_holdout, does not move with buffer_cap above 180 rows. Whether the allowance is "the bar" after OD-11 is a reading, not a code fact.
- The four points of disagreement: (a) the predicate's unit: refits (code) against seeds times turnovers (stats, method); (b) the budget's unit: seeds times turnovers (stats, method) against eligible chances (code); (c) whether buffer_cap may be the axis: no, it changes the bar (method) against yes, the allowance does not move (code); (d) the label recorded in RETEST-RECORD: ticks (method; code for the predicate) against no stated label (stats), with units available for the budget (code).
- What r4 writes meanwhile (the common ground only): the NULL-RECORD of either criterion carries ticks per run and seeds, and the candidate counts side by side as covariates (refits with a retained model; seeds times post-fill turnovers; eligible chances where defined). The axis and unit of the 10x are OPEN-12 until the debate rules.
- CONFIRM-PASS POSITIONS added in r5 (information for the debate; nothing is picked). Stats (r4 confirm): the M in the mde (1.6 / M) must count effectively independent chances, whatever label RETEST-RECORD carries. Refits are acceptable as the predicate's AXIS but NOT as that M: at harness cadence 3 refits fall in a 60-row turnover and consecutive refits share 980 of 1000 rows, so counting refits makes M about 3 times too large and the mde about 3 times too small (hand-computed, stats panel), and an underpowered search would read as a powered null (P8 item 4). Eligible chances (budget) are a subset, at most one per post-first episode per seed, so they can only make the mde more conservative, on two conditions: eligibility is an operational rule fixed before data and computed from the recorded per-refit covariates (room, adopted, pruned, remaining allowance; 8.2), and an episode counts at most once. buffer_cap as the axis: no objection in principle, but a re-test at another buffer_cap measures a different engine (the fit's room of 752 moves with the buffer, J1), and keeps "same endpoint, bar and control" (POLICIES 959) only if the debate rules that the allowance is the bar AND states that the claim then covers more than the default engine. Method (r4 confirm): predicate unit is seeds times post-fill turnovers, not raw refits (same 980 of 1000 reason; threefold overstatement, hand-reasoned). Budget unit: "eligible chances" is acceptable as a refinement of independent counting, provided eligibility (the fit's room net of prune churn could exceed the remaining allowance at some refit) is defined before data and decided from the logged per-refit room, adopted and pruned counts, NEVER from whether the bind happened. Point (c) CONCEDED by the method panel: ng_snn.py:152 holds the allowance at 60 for every n of 180 or more (180 // 3 = 60, hand-computed), so a larger buffer does not move the allowance; with the allowance read as the bar, a buffer_cap re-test keeps endpoint (whole-batch refusal on cumulative spend), bar (60) and control (the planted allowance), and the method panel no longer objects to buffer_cap as the budget's axis, recorded as axis=units with the fit's unit bound as the integer; whether it is preferred to more ticks is the judge's call; the predicate stays on ticks. Code (r4 confirm): the debate brief should quote 8.1's code fact (ng_snn.py:152), not A.2 alone, because A.2 lists the method panel's "changes the bar" claim without it. Point (c) is therefore narrowed to the stats panel's condition (state that the claim covers more than the default engine) and the reading "the allowance is the bar"; the unit of count (a), (b) and the label (d) remain open.

PANEL CONFLICT PC-2. Whether episode boundaries may re-phase at a restart (touches 3.3a, 3.9, red 5b).
- Stats panel (C4 b): name the persisted monotone origin the boundaries are measured from, OR disclose that boundaries re-phase at each restart and say how the open episode is closed when they do.
- Method panel (finding 16 a): red 5b also asserts that a restarted engine opens its next episode at the same transition as an uninterrupted one, OR the rule persists the running transition count. Re-phasing is not offered as an acceptable end state.
- Code panel (iii, item 1) is orthogonal and folded: count in transitions actually buffered (the append at neurogenesis_engine.py:533), not in observed.
- Disagreement: stats allows a disclosed re-phase; method requires the same next boundary, which needs a persisted count. r4 writes only the common ground (3.3a): the boundary origin is named in the frozen text, and the choice is OPEN-11.
- CONFIRM-PASS POSITIONS added in r5 (nothing is picked). Stats (r4 confirm): WITHDRAWS the re-phase alternative of its C4 (b) and takes the method panel's position, a persisted running buffered-transition count so a restarted engine opens its next episode at the same transition as an uninterrupted one (OPEN-11 option a). Reason: if boundaries re-phase at each restart, the grid, and so the chance count M and each episode's allowance, depend on when restarts happened, and the 10x re-test could not hold endpoint and bar fixed (POLICIES 959) across runs with different restart timing; red 5b then asserts the same-next-boundary property. Method (r4 confirm), a different proposal: a disclosed re-phase together with a stated rule for closing the open episode at restart is acceptable on throwaway homes for build-order steps 5 to 10, and the persisted count (option a) is REQUIRED before plan step T2, by analogy with how OD-9 was ruled ((b) now, (d) before T2); under either option red 5b asserts the property in force; the re-phase is counted in M_eff for the budget search (3.3a item 7); throwaway-home runs should avoid restarts inside a registered horizon so a re-phase never touches a counted chance. The panels now differ on timing (persist now, or persist before T2), not on the end state. The conflict stays open for the debate.

PANEL CONFLICT PC-3 (NEW in r5). The first episode's allowance, and what episode is "post-first" (touches 3.3, 3.3a item 3, 3.4, 4 red 4 and red 5c, 8.1, 8.4). Raised independently by all three r4 confirm files (stats N1, method N1, code C1); r4 carried two rules for one thing and r5 picks neither.
- Rule A (r4 3.3 and 3.4, red 4, red 5c, 8.1): the first episode's allowance is every buffered transition. It rests on: the first episode has no preceding turnover to size it, and, at a full default buffer, one fit's unit bound is 752 (940 minus 188; ng_snn.py:422, 525, 527 re-read; hand-computed) which is below the buffered count of 1000.
- Rule B (r4 3.3a item 3, from the code panel's ruling iii): the allowance of an episode is refit_holdout(n) at the OPENING refit's n (ng_snn.py:152, min(60, n // 3), re-read), written into the opening row (3.9). It rests on that line and on the stop rule testing cumulative spend against whatever the allowance is (growth_stop.py:202, re-read).
- Facts both rules face. At a full buffer Rule A gives 1000 and Rule B gives 60 (hand-computed, code panel and stats panel). A never-grown engine's first refit comes at tick 20 on the harness with about 19 buffered pairs, since one observe and one sleep tick make a pair and the buffer trails by one row (neurogenesis_engine.py:171-180, 594; hand-reasoned, stats panel; carried), so the first episode opens on a small, partly filled buffer unless the standing problem is opened on a hydrated or restored engine; there Rule A gives about 19 and Rule B gives refit_holdout(19) = 6 (19 // 3 = 6, hand-computed, code panel). The 1000 and the 3 times 752 = 2256 of 3.3 describe only a full-buffer case. Below n = 180, refit_holdout(n) = n // 3; while n is under 60 each refit's 20 new rows pass a turnover boundary, so the episode is one refit (code C1, hand-reasoned); "about three refits" holds only at a full buffer.
- What follows from each. Under Rule A: the vacuity claim (3.3) holds only for a single-refit first episode and must otherwise be argued cumulatively; the case (i) split-off of the first episode (8.1) and the "covers nothing" sentences of red 4 and 5c stand; the F10 arithmetic of 3.4 stands. Under Rule B: a full-buffer first episode is an ordinary 60-unit episode, is NOT vacuous and can bind (method N1); the vacuity disclosure, the 8.1 split-off, red 4 and 5c "covers nothing" and the F10 figure all rest on the other reading and fall; red 4 may then claim a budget component for the first batch, and that claim needs its own red. Either way "post-first" changes with the rule, and so does M_eff of the budget search (8.4 line on scale; stats N1).
- What the ruling must state (all three panels): which refit opens the first episode (at what n), its allowance, when it ends under 3.3a item 5, and whether the standing problem is opened on a hydrated or restored engine rather than a never-grown one; then the vacuity disclosure (3.3, 3.4, 4 red 4, red 5c, 8.1) is re-worded to match. The code panel also allows routing it to the OD-11 decision row; either route needs the rule stated once in the frozen text.

### A.3 Departures from rulings of the OD verdict (panel fix folded; reversible by the judge or a debate)

- VC-1, red 2 "beside the structure-free SOLVED rate". The OD verdict (its correction 6; its step 8, line 421, re-read) counts a structured-condition SOLVED reading only beside the structure-free rate. Stats C5 and method finding 6 both read that as an unregistered arm comparison. Folded: red 2 is existence only (the refusal behaviour under a SOLVED reading); the structure-free SOLVED rate is printed beside it for description, with no counting rule and no claim that SOLVED tracks learnable structure. The verdict's reason stays on record (on a 60-row slice with a strict comparison a SOLVED reading can occur with nothing to learn); the panels answer that the structure question is carried by the independent instrument control (peak = 1.0). If the claim is wanted, it owes its own P1 section.
- VC-2, degenerate pilot SD. The OD verdict (lines 197-198, re-read) says a zero pilot SD gives a count of zero and "the panel decides". Stats B4 and method finding 14 call that a decision after data. Folded: a pre-data rule (9.2); the cap value is OPEN-9.
- VC-3, OD-1 trace. r3 had added a decision trigger ("level stretch", "keep accumulating") and a changed control that the OD verdict did not rule (verdict lines 91-97, re-read). Stats B2 and method finding 9 both object. Folded: the verdict's words are restored (3.4): report-only, triggers nothing, control is the no-slot engine. The method panel's second option (define the trigger operationally) is not taken, because it would let a data pattern create a build duty against a bar fixed after the fact; it is named here so a debate can take it.
- VC-4, OD-13 "by analogy". The OD verdict ruled the pause is covered only by analogy to POLICIES 600. Method finding 5 and code F9 read POLICIES 982 ("Owner-drawn P4d parts are never deleted on a null; they still get a NULL-RECORD", re-read) with 577 ("Pause at a budget (owner decision)", re-read) as covering it directly. Folded: both grounds written (8.3); the ruling (a failed budget red removes the turnover form only) is unchanged; the pause itself gets a NULL-RECORD if the budget null fires.
- VC-5, build order. r3 section 12 did not carry the OD verdict's order (stats B1). Restored in section 12.

### A.4 OPEN fields (named; options neutral; nothing here is a chosen value)

| id | where | what is needed | options, stated neutrally |
|---|---|---|---|
| OPEN-1 | 1.3 | position of the PRE-FIT ask in the refit | (a) before the floors-row append at neurogenesis_engine.py:655; (b) after 655, at or beside the existing gate consult at 662. Row consequences are in 1.3 |
| OPEN-2 | 1.3 | position of the POST-FIT ask | (a) after the prune and survivor re-index (746) and before the scoring and trajectory append (747-752), refusal scoring the retained model as 667-682 does AND returning before the model adoption at neurogenesis_engine.py:769-770 (code C4); (b) after 752 |
| OPEN-3 | 9.2 | the interval level behind the half-width target | one-sided or two-sided; a level value. No level is registered anywhere. The stats panel's worked example uses a two-sided .95 normal quantile only as an example (HYPOTHESIS that this level is wanted) |
| OPEN-4 | 9.2 | method and level of SD_upper | (a) a named upper confidence bound on an SD (for example one-sided chi-square) at a stated level; (b) another named bound; the level is not chosen here |
| OPEN-5 | 9.2 | normal or t quantile in the count formula | (a) normal quantile; (b) t quantile with n minus 1 degrees of freedom. Must be the same interval the report computes |
| OPEN-6 | 9.2 | how "assurance .8" is carried | (a) the SD_upper level carries it and the phrase "raised to meet" is dropped; (b) a separately named method |
| OPEN-7 | 9.2 | the pilot's seed count | a disclosed session call, registered with its relative standard error about 1 / sqrt(2 (n minus 1)) (normal approximation, HYPOTHESIS near rates of 0 or 1) |
| OPEN-8 | 9.2 | the three block base integers and sizes; q, the number of qualifying peak = 1.0 seeds | author's to register before any run; none inside 9000 to 9999 |
| OPEN-9 | 9.2 | the cap on the main count | computed from the sanity ceiling (an SD of a rate is at most 0.5) with the formula's own quantile once OPEN-3 and OPEN-5 are fixed. Stats panel's worked example for a two-sided .95 normal quantile: 35 (hand-computed by the stats panel, re-checked by hand by this lane) |
| OPEN-10 | 8.4 | r*, the rate of interest per effectively independent chance, for the predicate-reachability search and for the budget-binding search | (a) derived from a stated reason; (b) a disclosed session call. Also the smallest M_eff that makes a first search a powered null. TIMING (method C4): filled BEFORE any existence-block data; a value chosen after any existence-block data voids 8.4 |
| OPEN-11 | 3.3a, 3.9 | the origin episode boundaries are measured from, and what a restart does | (a) persist a running buffered-transition count (in the opening ledger row or elsewhere) so boundaries do not move; (b) disclose that boundaries re-phase at each restart and say how the open episode is closed (method confirm: acceptable on throwaway homes for steps 5 to 10 only if option (a) is required before T2). Per PC-2 |
| OPEN-12 | 0.1, 8.1 | the unit and axis of the 10x re-test | per PC-1 |
| OPEN-13 | 6.4 | the exempt set for the "non-test call may not pass a density" red | (a) tests/ plus named self-check entry points (growth_loop.py main()); (b) move main() onto the named-fixture reference |
| OPEN-14 | 7.3 | the P3 exemption row: date, expiry, retirement trigger if T2 never lands | the orchestrator writes the row; no date or expiry is supplied here |
| OPEN-15 | 1.5 | whether the OD-9 restored-engine red hydrates the buffer | (a) hydrate through restore_transitions (neurogenesis_engine.py:566-587); (b) do not hydrate and wait for enough percepts to pass the early returns at 641 and 651 |
| OPEN-16 | 6.4 | which Part B table entry is read, pooled or a band | carried from r3: the decision row names it |
| OPEN-17 | 9.2, 12 step 10 | the seeds of the flip-rate re-run after the budget half changes the gated engine (stats N3): r4 says "FRESH registered seeds" but registers only three blocks | (a) register a fourth contingency block now (base and size added to OPEN-8); (b) name the re-run's seeds by a dated pre-data amendment before it runs, disjoint from all three registered blocks |

## 0. What is ruled, what is open

RULED by the first verdict (carried in substance): O1 YES (standing problem percept.next_category with a pre-registered solved predicate); O2 NO (the strict
reading, no default growth until a problem is posed, is refused and stays the named fallback, section 8); O3 YES (declared placement constants, stacking
disclosed, density value not approved); O6 direction (units, per-episode budget equal to new transitions in the opening turnover, post-fit whole-batch refusal,
own opening rule in the Ledger; confidence low); O7 (rule keyed on "a ledger is held", no interim refusal built).

Every former OPEN DECISION below is now a RULED line citing the OD verdict section. Each ruling is marked READING UNTIL FROZEN: it is the judge's choice
between options, a reading this pre-registration follows, not a freeze and not a decision row. Decision rows are written by the orchestrator, not by this file.
The one item that stays open is OD-13's owner question (the pause), which is re-put to the owner (section 8).

| id | former open decision | ruling (OD verdict section) | status | section here |
|---|---|---|---|---|
| OD-1 | k_max for the standing family | (b) exempt the standing family, throwaway homes, by an orchestrator decision row; a unit and birth-row trace per turnover is owed before plan step T2, REPORT-ONLY; a dated decision row that reads it decides whether a derived bound (c) is owed (OD-1) | RULED, READING UNTIL FROZEN | 3.4 |
| OD-2 | density value and site | (a) G4 Part B's record owns the value; MEASURE FIRST; the record is absent in int3, so no production call site carries a density yet (OD-2) | RULED, READING UNTIL FROZEN | 6.4 |
| OD-3 | source of the measured SD | (b) a registered pilot, across-seed SD only, upper bound carried; (c) for the existence checks (OD-3) | RULED, READING UNTIL FROZEN | 9.2 |
| OD-4 | precision target | (a) confidence-interval half-width below 1/6 per refit, a precision target only; (b) a difference between arms is refused (OD-4) | RULED, READING UNTIL FROZEN | 9.2 |
| OD-5 | looks, spending, futility, cap | (a) one-shot fixed count after the pilot; no looks, no spending function, no futility bound; assurance .8 as a disclosed session call (OD-5) | RULED, READING UNTIL FROZEN | 9.2 |
| OD-6 | stream parameters for the arms | the stream's two existing conditions are the arms; peak = 1.0 only as an instrument control with a cycle-length guard; no grid now (OD-6) | RULED, READING UNTIL FROZEN | 4 |
| OD-7 | margin in the predicate | MEASURE FIRST; no margin; nothing triggers one; (b) preferred over (c) if one is ever opened (OD-7) | RULED, READING UNTIL FROZEN | 1.4, 5 |
| OD-8 | seed set | one fixed count per condition by formula from the pilot, by pre-data amendment; three disjoint seed blocks; horizon of fill plus one full buffer (OD-8) | RULED, READING UNTIL FROZEN | 9.2 |
| OD-9 | last trajectory row with no floors row at its tick | (b) now, a third named reading; plus (d), save the floors tick, built at verdict step 7 and required before T2 (OD-9) | RULED, READING UNTIL FROZEN | 1.5 |
| OD-10 | status of the flip-rate report | (a) one-shot descriptive report, no multiplicity correction; "up to 3 endpoints" removed; no flip-rate value triggers any build step (OD-10) | RULED, READING UNTIL FROZEN | 9.1 |
| OD-11 | budget form against P4d's persisted baseline | (b) the turnover form is a reading of P4d that needs its own decision row, departure disclosed; (c) named as the owed later form (OD-11) | RULED, READING UNTIL FROZEN | 3.9 |
| OD-12 | null-scale axis | (b) stream length as the count of chances, for both criteria; (c) seeds only is refused; a DISPUTED AXIS the panel must confirm (OD-12) | RULED, READING UNTIL FROZEN; panels confirmed (b) with conditions but CONFLICT on the unit of count and on buffer_cap (PC-1, OPEN-12) | 8 |
| OD-13 | what a failed budget red removes | (a) the turnover form only; the pause stays owed and is re-put to the owner (OD-13) | RULED for the form; the owner QUESTION STAYS OPEN; ground widened to POLICIES 982 with 577 (VC-4) | 8 |
| OD-14 | stream for the weld-shut red | (b) concatenation into one engine, structured then structure-free, switch by rule after the first refused SOLVED refit (OD-14) | RULED, READING UNTIL FROZEN | 4 |

Source facts carried (the OD verdict's J1 to J9, read by that judge; re-listed where used): J1 the fit's unit bound is 752, not 940 (section 3, 8); J2 delta = 1 and
patience = 48 (section 8); J3 floors-row tick after a restore (1.5); J4 the harness stream (4); J5 the peak = 1.0 cycle-length case (4); J6 the held-out slice
follows a stream switch quickly (4, 9.2); J7 no restart-surviving transition count (3.9); J8 the Part B record is absent and is a table (6.4); J9 k_max is enforced
in one place, and 60 and n // 3 are CHOSEN (3.2, 3.4).

## 0.1 NULL-RECORD format (r4: method findings 1 and 2, stats C10)

The policy's mechanized lines, re-read by this lane (gates/null_scale_gate.py:13, 15, 17; POLICIES 954-956):

~~~
NULL-RECORD: <method> | units=<int|n/a> | ticks=<int|n/a> | seeds=<int> | mde=<number|n/a> | retest=<R>
RETEST-RECORD: <method> | axis=<units|ticks> | <axis>=<int> | result=<null|charges> | of=<repo path>
R := REF:<repo path>#<method> | PENDING since <40-hex sha> | STRUCTURAL: <reason, at least 20 chars> | NOT-NEEDED: harm <reason, at least 20 chars>
~~~

The gate reads only lines that begin with "NULL-RECORD:" with a colon (null_scale_gate.py:62, RECORD_RE, re-read); lines inside a fenced block are examples (line 11). r3's pipe layout (criterion, attempt set, scale, controls, re-test state, routing in one line) did not match, so a null written that way beside a delete-on-null sentence would have read as unrecorded. FIX, carried into every null this document can produce (predicate, budget, weld-shut, flip-rate): the record is the gate's line VERBATIM, and r3's extra fields go on the lines below it: criterion; attempt set (streams, seeds, buffer fill, inherited-unit count, ticks per run); instrument controls (section 10 control for that row: passed or failed); routing (HELD or released); the candidate counts M as COVARIATES (refits with a retained model; seeds times post-fill turnovers; eligible chances where defined; per PC-1, OPEN-12), while the record's single mde= field is computed from the M_eff that the PC-1 ruling defines and from no other count, so it cannot be chosen after data from whichever count gives the smaller figure (method N4); and the two zero-event bounds.
The HYPOTHESIS tag r3 put on the field list is LIFTED: the policy's fields (units, ticks per run, seeds, mde one-sided .05 power .8, re-test state, POLICIES 954-956 re-read) are a subset of r3's, and the extras are allowed. The format question was the pipes, not the field list.
The mde of a search that finds zero events in M effectively independent chances is the power-.8 figure, about 1.6 / M (ln 5 is about 1.609; hand-computed, OD verdict, stats panel and method panel agree). The one-sided .05 upper bound, about 3 / M (ln 20, about 2.996), is reported beside it but is NOT the mde (stats B6 b; P8 item 1, POLICIES 955). Chances inside one seed are dependent (980 of 1000 rows shared between consecutive refits at a full buffer, hand-computed, OD verdict), so M is counted in effectively independent units (8.1, PC-1). A zero-event result is a null only if its mde is at or below the registered r* (8.4); otherwise it is INCONCLUSIVE. Deletion waits for the powered null and its 10x re-test (8.1, 8.4). A criterion that cannot go red at all follows case (i) of section 8.
This ticket file is outside the gate's corpus (specs/**/evidence and docs, null_scale_gate.py:11); the layout is used anyway so the lines can move unchanged.

## 1. The predicate (O1)

### 1.1 Statement

Standing problem id: percept.next_category (the design's example id; the final id string is part of the commit that opens it).

At a refit decision point, the standing problem reads SOLVED if and only if:

    the held-out accuracy of the PREVIOUS refit (the last trajectory row)
    is STRICTLY ABOVE
    the larger of that SAME refit's two floors (the majority-class floor and the persistence floor).

* The floor row is matched BY TICK to the trajectory row, not by list position. Both rows carry ticks (floors row at neurogenesis_engine.py:655, trajectory row at 667-683, R1).
* "Larger of the two floors" is adopted over the design's persistence-only floor (verdict O1 reasoning): answering the majority class would otherwise count as solved.
* Like for like: previous row against previous row. The consult precedes the fit and moves no counter.
* The instrument is the refit's held-out slice. The live counters are NOT used: they start at 0 in the constructor (R1, 433-435).
* A never-grown engine has no model and therefore no score. The predicate reads UNSOLVED by construction for it, and the budget and the label still apply to its first batch
  (verdict O1 item 3). This by-construction reading is reported separately and never counts as the UNSOLVED arm's red (section 4).
* Restore and ticks (correction 2, OD verdict J3, CONFIRMED by both debaters). Save writes the engine's current tick (neurogenesis_engine.py:882) and only the last floors row's two values
  (919-924); the trajectory tail keeps each row's own tick (897-905). Restore stamps the single floors row with the SAVED ENGINE tick (1037) and restores the engine tick itself (1003: self.ticks = max(self.ticks, ticks), which equals the saved tick on a fresh engine; re-read, code panel A7).
  In one process the two rows of one refit share a tick (655, then 682 or 752). After a restore the floors row and the last trajectory row therefore carry different ticks unless the
  save fell on a refit tick. Relaunches are routine by the engine's own comment (893). Section 1.5 rules what the predicate does then.

### 1.2 The ledger state stays OPEN for life

No row may write SOLVED for the standing problem. That covers set_state and also record_attempt(solved=True) (verdict O1 item 2; on base, growth_loop.py:206-207 is the FOLD: an attempt row with solved true folds to SOLVED there; the WRITES are record_attempt (259-260) and set_state (262-264), re-read, and the refusal belongs at those two writers or in the standing family's own rule. Changing only the fold would still write a SOLVED row into the store and only read it differently (code F6; that the store is IMMORTAL for problem rows is HYPOTHESIS: growth_loop.py:278 establishes immortality for UNIT birth rows, carried from the code panel, code C3). So a refusal here is a behaviour change with its own red, section 4). The solved predicate is evaluated each refit and gates growth; it is never persisted
as a closing state. A problem that can be closed by a row would also feed the shared baseline (which reads SOLVED problems only) and corrupt the taught family's currency (verdict J3).

### 1.3 Where it is asked

* The verdict is GrowthStop.should_grow_problem (the one stop rule), fed by observe_problem every refit. It is asked from a new admission slot in the engine's refit, not only from
  the existing growth_gate consult, because that consult needs an existing model and is skipped for a never-grown engine (R1, 662-666; verdict O1 item 3).
* The floors are read by the object that holds the engine (PerceptProblem). The growth_gate callable keeps its one-argument signature.
* The slot is asked TWICE per refit: before the fit, for the predicate (a solved problem then costs no fit); and after the fit and prune, for the budget and the labels (the batch
  size exists only then). (verdict O1 item 5)
* A refit refused at either point, WHEN A RETAINED MODEL EXISTS, takes the measurement-only branch: it scores the retained model on the fresh slice and appends exactly one trajectory
  row. Without this the last row never changes, the predicate reads solved for ever and the pause welds itself shut (verdict O1 item 6).
* A NEVER-GROWN engine refused by the slot (at the pre-fit ask or at the post-fit budget ask) has no retained model to score. It cannot take the measurement-only branch and appends NO TRAJECTORY ROW (R3). The next refit then reads UNSOLVED by construction again.
  CORRECTION (code F1, re-read by this lane): r3 said the early returns at neurogenesis_engine.py:641-642 and 651-652 also leave no floors row. Those returns fire only when data are too short (too few held-out rows, fewer than two categories, too few training rows); a slot refusal never triggers them. The floors row is appended at 655 (self.baselines.append((self.ticks, ...))), BEFORE the existing gate consult (662) and before the fit (715). So whether a refused never-grown engine leaves a floors row depends on where the slot sits, which r3 never said. Registered here as two OPEN fields:
  OPEN-1, the PRE-FIT ask position. Option (a): before 655. A never-grown refusal then leaves no floors row and no trajectory row; but a refusal WITH a retained model takes the measurement-only branch and must itself append this refit's floors row and trajectory row at one tick, or the "(b) cannot deadlock" claim of 1.5 fails. Option (b): after 655, at or beside the gate consult at 662. The floors row is then always present, and a never-grown refusal leaves one floors row and no trajectory row. Because the predicate matches floors rows to trajectory rows BY TICK (1.1), a floors row with no trajectory row yet is not misread under (b) (hand-reasoned, this lane).
  OPEN-2, the POST-FIT ask position. The post-fit ask is necessarily below 655, so a never-grown engine refused there ALWAYS leaves one floors row and no trajectory row (code F1). Option (a): after the prune and survivor re-index (746) and before the scoring, the decide-record and the trajectory append (747-752); a refusal with a retained model then scores the retained model as the closed-gate branch does (667-682) and appends one row. Option (b): after 752. Then a trajectory row describing the REFUSED model would already exist (model.n_units and its accuracy, 750-752), which breaks "exactly one row, of the retained model"; this lane found no way to keep both under (b) without removing that row (adoption of the model is self._model = model at neurogenesis_engine.py:769 and self._batch_beta at 770, read by this lane in r5, int3 worktree read only, so under option (a) a refusal placed between 746 and 747 must return BEFORE 769 and 770, or the refused model is adopted anyway; code C4).
  The bypass red's expected trace is written per ask in section 4, red 4.
* WHAT A POST-FIT REFUSAL MUST UNDO (code F4, re-read 725-748). By the post-fit ask the refit has already changed engine state in place: self._placement is extended at 732-734 (or truncated at 736), self._pruned is set at 738, the survivor mask re-indexes _placement at 744-746, and _record_decide runs at 748. A refused batch that keeps the old model but leaves _placement mutated breaks the index alignment between _placement and the retained model's W rows, the integrity failure the engine's own comment names (739-743). For a never-grown engine it leaves placements with no model. Registered: a post-fit refusal restores _placement (a snapshot taken before 725) and _pruned, and states whether _record_decide's counts describe the retained model's scoring, as at 678 on the closed-gate branch. Red 8 (section 4) owns it.
* TWO CONSULTS (code F13, re-read brain.py:1570-1578 and neurogenesis_engine.py:662-668). The default Brain builds the engine WITH growth_gate=self._growth_gate_verdict. The standing slot therefore coexists with the live gate consult at 662; on the closed-gate branch the instrument is _batch_beta (668) and on the fit path the accuracy comes from model.predict (747). Registered: which consult runs first when both exist is part of OPEN-1, and the predicate reads whichever trajectory row either branch appended. The "one stop rule" claim above holds only if one of the two consults is retired or the order is registered (HYPOTHESIS: GAP3's T6 retires one; not read).
* With no budget form in place (see section 8, OD-13), the standing family makes only the pre-fit ask, observed with spend 0, allowance 0 and batch 0, which reduces the one stop rule
  to the predicate; the post-fit ask does labels only (OD verdict, OD-13).

### 1.4 No margin in the first build (OD-7: RULED, MEASURE FIRST; READING UNTIL FROZEN; OD verdict OD-7)

No margin constant is added. A margin would arbitrate behaviour and so falls under P1; no derivation exists (P1, POLICIES 145-148, as cited by the OD verdict). The choice among
(a) no margin ever, (b) a margin derived from the instrument's own measured variance, (c) hysteresis, is NOT made here and is NOT triggered by any report value (OD-10, section 9.1).
If a margin amendment is ever opened by its own dated decision, (b) is preferred over (c): hysteresis needs remembered state that must survive a restart and restart state is already
thin (J3). Between the two (b) forms offered (a spread from the refit's own rows; a quantile of accuracy minus the larger floor on the structure-free condition, where the true state
is known) the OD verdict does not rule; the quantile form has a named null distribution and P1 names a running quantile as an accepted form (146), so it should be examined first.
The smallest instrument is the flip-rate report (section 5) plus two per-refit records, units added and units pruned, so the report shows whether a flip costs anything. CORRECTION (code F2, re-read 667-683 and 725-752): these are NOT columns that exist already. The trajectory row is (tick, n_units, acc) at 682 and 752; units added is a local variable (726-727) that is never stored; self._pruned is set only at 738 on the fit path and the closed-gate branch (667-683) does not touch it, so it would keep the last fit's value through every measurement-only refit (other writers of _pruned were not searched by this lane; the code panel reports none). A difference of n_units between rows mixes adds and prunes. So both are NEW per-refit records, written on both branches (0 and 0 on the measurement-only branch), a new instrument that owes its own planted red (9.2 instrument line).
Not verified: the cost of a flip on any stream.

### 1.5 Tick matching with no match (OD-9: RULED, READING UNTIL FROZEN; OD verdict OD-9)

RULING (b), now: when a trajectory row exists and no floors row matches its tick, growth is refused under a THIRD named reading (neither SOLVED nor UNSOLVED) and the
measurement-only branch still runs. An empty trajectory stays UNSOLVED by construction. (b) cannot deadlock: with a retained model the refused refit appends a floors row and a trajectory
row at one tick (655, 682), so the next refit reads a matched pair.
ALSO ADOPTED, the unlisted option both debaters reached independently, (d): the growth blob saves the floors row's own tick as one more optional member, and restore uses it instead of
the save-time tick. (d) is built at verdict step 7 and is REQUIRED before plan step T2; it is not required for steps 2 to 6 on throwaway homes. With (d) in place, (c), a named error,
applies only to a blob whose saved member disagrees with every trajectory tick.
Why (OD verdict): as the code stands the mismatch is the normal state at the first refit after any restart not taken on a refit tick (J3). P4d names one trigger, "Grow only while a problem's
solved predicate fails" (574), and an unreadable predicate has not failed. (b) alone still makes a restarted engine behave differently from an uninterrupted one for one refit interval
(20 ticks, 386); (d) removes the cause, follows the file's own additive precedent (890-924, no format bump) and matches the engine's stated aim that "a restart is not amnesia" (1023-1025).
Flip-rate rule: an unmatched reading is counted separately and is not a flip.
Tagged, not relied on: the OD-9 debater's citation of POLICIES 1081-1084 for byte-identical continuation. Those lines describe the replay-snapshot gate; that they bind the growth blob is HYPOTHESIS.
The restart tests do not assert continuation equality (J9).
Not verified: where and when the blob is saved; whether any test or T0 capture pins the blob's bytes (if one does, the member is written only when the slot is set, decided by running the T0 match
test on the exact head, verdict step 8).
Reds owed: the review's planted case (a trajectory row with no floors row at its tick); a restored engine whose blob tick is off a refit tick grows nothing at its first refit THAT PASSES THE EARLY RETURNS AT 641 AND 651, appends exactly one trajectory row, and decides normally at the next (code F5, re-read). A restore does not refill the buffer: restore_growth_state never touches _buf_x, and hydration is a separate construction-only call (restore_transitions, 566-587, re-read). A restored engine with a short buffer returns early at 641 and appends neither row (hand-computed by the code panel: restored at tick 55 with no hydration, a refit at tick 60 has 4 rows, refit_holdout(4) = 1, below 3). The "(b) cannot deadlock" claim therefore holds for a refit that reaches 655, which is what the red asserts. Whether the red hydrates the buffer is OPEN-15. Step 7, separate commit: an off-refit save restores a matched pair; an old blob without the member still restores and takes (b); a
disagreeing member is refused.

## 2. What the predicate does and does not claim (disclosures owed before the first labelled batch reaches a durable lake)

2.1 Held-out is per refit only. "Scored on data the growth did not fit" holds for one refit at a time. Inherited units are seeded from earlier fits and the held-out rows are scattered
through the stream (verdict O1, citing neurogenesis_engine.py 612-614 and 712-715; 712-715 re-read by this lane: the refit seeds the new fit from the retained model's W and b; 612-614 confirmed by the code panel A13, carried, not re-read here), so a row held out now may have trained an earlier unit. The solved reading is
a claim about data this refit's fit never saw, not about data the whole lineage never saw. This is a DEPARTURE from the P4d sentence "scored on data the growth did not fit" (POLICIES 575-576, re-read), not only a caveat; it is disclosed (P8 item 4) and, like OD-11, is ROUTED to a decision row: a recorded reading of P4d 576 on the orchestrator's step-2 list (method finding 11). Further, the held-out slice takes the most recent rows of each category (ng_snn.py:217), so after
a stream switch the slice is made of post-switch rows within roughly one slice-worth of new rows per category, not after the whole buffer has turned over (OD verdict J6, hand-reasoned; the
exact tick comes from the run).

2.2 The predicate is a gate on growth, not a measure of improvement. A solved reading says the retained model beat both floors on one slice. It does not say growth helped, and an unsolved
reading does not say growth will help. Labels are provenance (design, section 7).

2.3 The standing problem id does not make the default path a taught problem. The stream is the brain's own percepts; no task was posed (design, section 2).

2.4 The held-out slice is small and noisy per refit. The slice size is in a file: refit_holdout(n) = min(60, n // 3) (ng_snn.py:149-152) (correction 3; no longer a HYPOTHESIS), so at a full
buffer it is 60 rows, and accuracy and floors move in steps of 1/60 and a tie reads UNSOLVED (hand-computed, OD verdict OD-7). The buffer cap of 1000 is the constructor default
(neurogenesis_engine.py:387, OD verdict J1; no longer a HYPOTHESIS). The slice size actually used is still taken from each run (section 5).

## 3. The budget rule (O6 items 1 to 5)

3.1 Denomination: units, counted by the ledger. Not BudgetValues.first (52), which is the taught text encoder's width (verdict O6 item 1).

3.2 Budget per episode: the number of NEW buffered percept transitions in the turnover that opened the episode (verdict O6 item 2). It extends the bound the fit already uses (units at most
training rows; ng_snn.py:525). It is adopted over "beta times the median of own past spends" because no beta value is established for the family (growth_loop.py:79 is a field annotation with no default; the read-only path builds BudgetValues(52, None) at 932 and main() builds beta=1.5 at 1233, all re-read; code F7). The standing family's own Ledger is built with beta None by the family's own constructor call, as a registered build value, citing 932 as the precedent. Choosing a beta would be a constant with no
derivation. CORRECTION 4 (OD verdict J9): r2's claim that the form "carries no free constant" is DROPPED. The source calls both 60 and n // 3 "CHOSEN, P1 debt carried" (ng_snn.py:171-172),
so the turnover form inherits two chosen values.

3.3 Turnover and counting rule (OD-11 item 2: RULED, READING UNTIL FROZEN; the judge's reading of r2 3.3, low to medium confidence, named for the panel). Turnovers are counted whether or not
the predicate reads solved. An episode opens at a turnover boundary where the predicate reads unsolved. Its allowance is that turnover's new-transition count, refit_holdout(n), 60 at a
full buffer. Counting instead "all transitions since the last episode" would let a long solved stretch produce an allowance above the fit's bound of 752 (J1, below), a budget that cannot
bind. A turnover while the predicate reads solved draws no budget (red 5a, section 4). Refits between turnovers may spend the open episode's remaining allowance, since the stop rule tests
spend plus batch against the allowance (growth_stop.py:202).
The first episode's allowance is a PANEL CONFLICT (PC-3): every buffered transition (this paragraph and 3.4) or refit_holdout(n) at the opening refit's n (3.3a item 3); neither is picked here. IF the allowance is every buffered transition, it cannot bind BY ARITHMETIC IF the episode is a single refit (a sufficient condition only; a multi-refit first episode is not excluded, code C2), because one fit's bound (752, J1) is below the buffered count. r3 stated this without the restriction; the code panel (F3) shows the stop rule tests CUMULATIVE episode spend (3.5a), and a first episode spans about three refits at the harness cadence ONLY AT A FULL BUFFER (below n = 180, refit_holdout(n) = n // 3, and while n is under 60 each refit's 20 new rows pass the boundary, so the episode is one refit; code C1, hand-reasoned; 60 // 3 = 20 re-checked by hand by this lane), so up to 3 times 752 = 2256 (hand-computed, code panel; 3 times 752 re-checked by hand by this lane) is not excluded by arithmetic against a 1000-transition allowance. The vacuity claim is therefore RESTRICTED to a first episode that is one refit, or must be argued cumulatively; it is DISCLOSED as such (P8 item 4). It holds only under the every-buffered-transition rule; under the refit_holdout rule a full-buffer first episode is an ordinary 60-unit episode, is not vacuous and can bind (PC-3). The constructed budget red aims at a later episode (section 8).

3.3a r4 conditions on the counting rule (code panel ruling iii, stats C4; both AGREE WITH CONDITIONS; all conditions folded).
1. Count turnovers in transitions actually BUFFERED: the append at neurogenesis_engine.py:533 (re-read), not in observed. observed (563) also counts the first unpaired percept and every percept after a sink refusal sets _prev to None (529-531), and it starts at 0 in each new process (452, carried).
2. Operationalized: the predicate is read only at a refit (tick(): 594-595, re-read). An episode "opens at a turnover boundary" means: it opens at the FIRST REFIT AT OR AFTER the boundary, using that refit's pre-fit reading. At the harness cadence that is every third refit (hand-computed, stats panel: 60 new rows over 20 per refit). Under the live wake and sleep blocks turnovers and refits do not align that way (carried).
3. Allowance is refit_holdout(n) at the OPENING refit's n (ng_snn.py:152, re-read: min(60, n // 3), so below a full buffer it varies from refit to refit); it is written into the opening row (3.9). This conflicts with the first-episode allowance of 3.3 and 3.4 (PC-3, not picked).
4. The allowance binds on CUMULATIVE episode spend (3.5a), because the stop rule tests spend plus batch against it (growth_stop.py:202, re-read).
5. An episode's unspent allowance LAPSES at the next boundary. Carrying it over brings back the accumulation the rule exists to prevent (stats C4 d).
6. Two departures, to be named in the OD-11 decision row (both written here so the row cannot omit them). (a) The first verdict's O6 item 3 words were "at least refit_holdout(n) new transitions AND the predicate reads unsolved" (DEBATE-GAP4-O1O7-VERDICT-fable.md:249, carried from the stats panel, not re-read by this lane); "at least" invites an accumulating reading, and the grid reading above is the judge's reading, not the literal words. (b) P4d 578-579 says at the limit the brain "keeps the problem OPEN to retry after sleep or new teaching" (re-read). Under the rule a paused episode retries at the next unsolved turnover, about one turnover later at a full buffer (hand-reasoned), which is neither sleep nor teaching unless a turnover is read as new teaching for a standing problem; that reading must be named in the row beside the running-baseline departure of 3.9 (method 16 b).
7. Restart (PC-2, OPEN-11). The persisted opening count of 3.9 lets a fresh process fold the OPEN episode, but the engine holds no restart-surviving transition count (J7; observed is not rehydrated, 566-587, re-read), so it cannot place the NEXT boundary. The frozen text must name the origin boundaries are measured from; the choice between persisting a running count and disclosing a re-phase is OPEN-11. Red 5b asserts whichever property is chosen. These choices determine M_eff for the budget search (8.4), so they belong in the frozen text, not the build.

3.4 k_max (OD-1: RULED, READING UNTIL FROZEN; OD verdict OD-1). The ledger's new_teaching draws at most k_max budgets per problem lifetime, k_max = 3 with the owner tag "(O2)"
(growth_loop.py:80). It is enforced in exactly one place read, new_teaching (growth_loop.py:266-272), written for a taught problem's outside teaching episodes (J9). Under turnover renewal an
episode opens every 60 new rows at a full buffer, so three draws would end default growth for the life of the lake. CORRECTION (code F10, re-read growth_loop.py:191): the open row counts as draw 1 (budgets_drawn = 1), and under 3.3, IF the first episode's allowance is every buffered transition, not 60 (PC-3, not picked), k_max would end default growth after the first episode plus two 60-row turnovers, that is the fill plus 120 new transitions at a full buffer (hand-computed, code panel), not after 180; the code panel reads this figure as resting on that rule, so it is HELD with PC-3. r3's 180 is dropped. The point is moot under the OD-1 exemption.
RULING (b): exempt the standing family from k_max, for builds on throwaway homes, by a dated decision row that the ORCHESTRATOR writes, quoting its authority (the owner's 2026-11-28
delegation, D-680, known to the OD judge only from the project memory index; its exact scope is HYPOTHESIS). This amends an owner-tagged value for one family.
Why: P1 "never keep a constant fixed" (147) and none of the three proven cases (150-154) fits (a); P4d keeps a paused problem "OPEN to retry after sleep or new teaching" (578-579), which a
lifetime cap of three contradicts for an endless stream. (c), a derived bound, cannot be picked today: no growth-per-turnover measurement exists in any file read, so (c) is MEASURE FIRST.
ATTACHED AND OWED before plan step T2: one report (words restored from the OD verdict, lines 91-97, re-read; VC-3). Smallest instrument: per turnover over the registered horizon, record retained units (the trajectory row carries them, neurogenesis_engine.py:752), units added, units pruned (the two NEW records of 1.4) and birth rows written. Arms: the two existing conditions (section 4), on the gated engine, so it runs only after the pause exists (build order, section 12). Red of the instrument: a planted trajectory and journal with known per-turnover counts is reproduced exactly. Control that is not the method: the same trace on an engine with no slot (today's ungated path). THE TRACE IS REPORT-ONLY AND TRIGGERS NOTHING: no bar and no "level stretch" is registered, and r3's added trigger ("a rising retained-unit trace with no level stretch, or birth rows that keep accumulating, makes (c) owed") is STRUCK, as is r3's changed control (the taught family at k_max = 3). Whether (c) is owed is decided before T2 by a dated decision row that reads the trace; the row, not the trace, is the decision (stats B2; method finding 9, first option; the second option, an operational trigger, is named in A.3 VC-3 and not taken).
Not verified: the exact scope of D-680; whether the standing family's own opening rule (verdict step 4) calls new_teaching at all; the unit trace on any stream.
First buildable commit: this section. Code rides verdict step 4 (growth/growth_loop.py): red first, a standing-family problem draws a fourth episode budget (on base new_teaching raises at the
fourth, 269-272); control, a taught problem is still refused at k_max.

3.5 The check runs AFTER the fit, in the slot. A batch that would cross the budget is refused whole (growth_stop.py:198-202, R1). Feeding a cap in advance is not available: the engine's l_max
defaults to None on the default brain (verdict J1). The fit's own unit bound, correction 1 (OD verdict J1, hand-computed): at the constructor default buffer_cap = 1000 (neurogenesis_engine.py:387)
the engine hands the fit its training rows, 1000 minus 60 = 940 rows (653, 715); the fit then withholds its own validation rows, n_val = max(8, int(0.2 * N)) when l_max is None (ng_snn.py:422),
0.2 times 940 = 188 withheld; the loop bound is the remaining n_tr (525, 527), inherited rows included: 940 minus 188 = 752. So the fit's unit bound at a full default buffer is 752, NOT 940, and
the room left for new units is 752 minus the inherited units, 692 when 60 are inherited (hand-computed, OD verdict). r2's 940 and 880 are replaced by 752 and 692.
J2 (OD verdict): one fit adds one unit per block (delta = 1, neurogenesis_engine.py:715; ng_snn.py:392, 414) and can stop itself long before the bound: at eps_tol (528), at an empty
candidate block (548-549), or after patience = 48 blocks with no held-out gain (ng_snn.py:246, 573-578), then rolls back to the best held-out width (584-586). So a batch above 60 adopted units
needs held-out gains that keep arriving past 60 added units. Whether that happens is HYPOTHESIS and needs a run (section 8). This is the per-batch route only; binding is on CUMULATIVE episode spend (3.5a), so a reader of this sentence alone must not take it as the whole.

3.5a Cumulative binding (code F3, CHALLENGE; re-read growth_stop.py:202, ng_snn.py:422, 525, 527, 340-372, neurogenesis_engine.py:744-746). r3 argued the budget per BATCH. The stop rule and r3's own counting rule work per EPISODE: refits between turnovers may spend the open episode's remaining allowance (3.3), and about three refits fall in one 60-row turnover at the harness cadence (hand-computed), so the budget binds when CUMULATIVE adoptions in the episode pass the allowance, not only when one batch does. The room per fit is the fit's bound minus the units held at that fit (752 minus held, at a full default buffer; J1, re-read), and prune_unearned can drop ANY unit, inherited ones included, whose removal leaves held-out error no worse (ng_snn.py:348-350, 358-362), which frees room for the next refit in the same episode; the engine re-indexes placement by the survivor mask (744-746).
Failing case for r3's per-batch route (hand-constructed by the code panel, not run; arithmetic re-done by hand by this lane): full default buffer, an episode opening with 700 inherited units. r3 8.1 routed this to "structural, case (i)" because 700 is at or above 692. Refit 1: room is 752 minus 700 = 52, and the fit adopts 50. Its prune drops 40 older units, leaving 700 plus 50 minus 40 = 710. Refit 2, same episode: room is 752 minus 710 = 42, and the fit adopts 30. Cumulative spend 50 plus 30 = 80 is above 60, so the whole-batch refusal fires at refit 2. A case sent to "deleted without a re-test" can bind.
Consequences, all folded: (1) a structural split-off is valid only if its written argument covers cumulative adoption WITH prune churn (amendment item 4: the argument owes its own check); r3's split-off of "any turnover at a full buffer with 692 or more inherited units" is STRUCK for that reason; (2) red 7 is re-aimed at cumulative binding across the refits of one post-first episode (8.2); (3) the first-episode vacuity claim is restricted (3.3).

3.6 Spend and births count the same set: the units ADOPTED. Birth rows are written for survivors of the refit's own prune only, before the model is adopted, so that unsettled (births minus charged
spend) stays consistent (verdict O6 item 5).

3.7 The standing family opens through its own rule in the Ledger, not through the shared baseline and not through open_problem as it stands: that path takes a named refusal when a SOLVED taught
problem exists while beta is None, and checks the budget against n_codes, which the percept path does not have (verdict J3 and O6 item 6).

3.8 Birth rows carry the caller's encoder, not the text-encoder literal. A percept unit journaled under "text_features n_in=52" would be recorded as a unit of the taught text encoder in an immortal
row (verdict J2). Whether a percept unit has an honest value for every field the birth row requires (w_in, threshold, window, sign, out) is NOT established; the window is the doubtful one
(HYPOTHESIS: a percept unit has none). If it has none, the build must say so rather than invent one.

3.9 Where the allowance and spend persist, and the departure from P4d (OD-11: RULED, READING UNTIL FROZEN; OD verdict OD-11).
RULING (b): the turnover form is recorded as a READING of P4d that needs its own decision row (written by the orchestrator), with the departure disclosed. P4d (POLICIES 577-578) says each problem's
growth spends a budget "relative to a persisted running baseline (P1)"; the turnover form is not a running baseline. It is a DISCLOSED DEPARTURE (P8 item 4) and is not claimed as a P1 case: none of P1's
three cases can be named for (a) (150-154), the guard is "defeasible only by gate evidence" (150), which a debate is not, and the sentence is tagged an owner decision (577). The incumbent already has a
bootstrap-then-baseline shape (234-244), so the row can honestly call the turnover form the family's BOOTSTRAP value. The row names (c), a term from the family's own past spends, as the owed later form,
MEASURE FIRST, not built now: (c) today would need a multiplier with no derivation (beta None by the family's registered constructor value, see 3.2; the multiplier has no derivation).
Persistence (correction 5, OD verdict J7, replaces r2's HYPOTHESIS). r2 held that the allowance might be derived from existing rows; that is REFUTED for the rows and state read. The engine holds no
restart-surviving count of transitions: observed starts at 0 in the constructor (452), counts per percept (563), and is not touched by transition hydration (568-569) or by restore_growth_state (937-1040);
a full buffer has constant length. The ledger's "teach" row carries no budget field and the fold reads none (growth_loop.py:192-197, 273). So neither the allowance nor the count it came from can be
re-derived from existing engine state or rows. THE ALLOWANCE AND THE TRANSITION COUNT AT WHICH THE EPISODE OPENED MUST BE WRITTEN INTO THE LEDGER ROW THAT OPENS THE EPISODE (and, per OPEN-11, whatever origin the boundaries are measured from). That is a new field or a new
op in the standing family's own rule. Code level (re-read growth_loop.py:188-211): the fold is an if chain with no else branch, so an unknown op is only appended to history; the code panel read _write (167-175, carried) writing kind "problem" with any op and extra fields. So a new op or field adds no new row kind at code level. Whether it enlarges the live writer set (the deferred C7 choice, 6.5) is the policy question, unchanged, HYPOTHESIS. On throwaway homes it is
buildable now; on the live home it waits for C7 and T2, which this ruling does not touch.
Not verified: whether the write-ahead transition record could serve as a persisted count (OPEN-11 option a).
First buildable commit: red 5b (section 4), a fresh process folding the same store reads the same allowance and spend for the open episode; on base no row carries an allowance, so it fails.

## 4. The reachable reds (P8 item 1) -- OD-6 and OD-14 RULED, READING UNTIL FROZEN

The predicate and the pause each owe a demonstration that the outcomes are reachable on the harness stream. A criterion that cannot go red at all is DELETED, not weakened, under section 8 case (i).
Every red below runs on a throwaway home with an explicit Ledger; none reads the live lake or the daemon.

### 4.0 The stream and the arms (OD-6: RULED; OD verdict OD-6, J4, J5)

The harness stream is SyntheticPerceptStream(seed=7, k_modes=5, peak=0.75, jitter=0.12, shuffle_transitions=False) (neurogenesis_engine.py:136); shuffle_transitions=True is "the structure-free
control" (130-132); the preferred next mode is a seeded shuffle that may have fixed points (107-109) (J4). The persistence-floor figure at one fixed point is (0.75 + 4 times 0.0625) / 5 = 0.2
(hand-computed, OD verdict).
RULING (B's form). The two arms are the stream's two EXISTING conditions, with no value chosen: the constructor defaults (structured) and the same call with shuffle_transitions=True (structure-free).
P8 item 2 names the label-shuffle null as a proper control (932-934) and the code already carries it with its meaning written down (130-132). P1: a grid's axes and steps are chosen numbers with no
derivation, so NO PARAMETER GRID is registered now; the closed attempt set is the two conditions times the registered seed block times the registered horizon. A grid over peak can be opened only by a
dated pre-data amendment after a NULL-RECORD. Recorded real percepts stay a later report-only third stream on a throwaway home, never a read of the live lake or the daemon.
INSTRUMENT CONTROL ONLY, never an arm: the planted cell peak = 1.0, on seeds whose start-mode cycle has length 2 or more, a condition computed from the seed and registered before data. Reason (J5): with
peak = 1.0 the chain is deterministic (rest = 0, line 110) and visits only the cycle of the permutation that holds the start mode (142, 148-157); if that cycle has length 1 the stream is one category for
ever, n_cat is 1 and every refit returns early (641), so the control produces no row at all. The control carries its own cycle-length GUARD: a seed with cycle length 1 is refused by the control itself.
Binding text for the reds (r4, VC-1): red 2 is an EXISTENCE check of the refusal behaviour under a SOLVED reading and nothing more. The structure-free condition's SOLVED rate on the same seeds is printed beside it for DESCRIPTION ONLY, with no counting rule and no claim that SOLVED tracks learnable structure. The OD verdict's reason for "beside" (on a 60-row slice with a strict comparison a SOLVED reading can occur with nothing to learn, HYPOTHESIS as to how often) stays on record; a chance SOLVED reading is still the branch firing, which is what P8 item 1 asks. Whether the predicate tracks structure is a validity question carried by the independent instrument control below, not by red 2. If a counting rule is wanted, it is a comparison of the two conditions and owes its own P1 section (9.1). Red 1 is taken on the structure-free condition at a refit with a retained model. Which condition gives which reading
is HYPOTHESIS until run.
Instrument control test (GAP4 lane, verdict step 6 file), red first: on a qualifying seed the peak = 1.0 stream yields a held-out accuracy above both floors and the structure-free stream yields one at or below
them, with the predicate not in the loop; a seed with cycle length 1 is refused by the control's own guard.
Not verified: whether the structure-free condition ever adopts a unit (prune_unearned itself now read: ng_snn.py:340-372 drops any unit whose removal leaves held-out error no worse; whether it fires on the structure-free stream is a run); every predicted reading.

Red 1, UNSOLVED arm. Shown only at a refit where (i) a retained model exists, and (ii) the previous refit's held-out accuracy is at or below the larger of that refit's two floors. The row is recorded:
accuracy, both floors, tick. Expected observation: the engine then grows at least one unit, the units are labelled and journaled. Taken on the structure-free condition (4.0). The first-refit case of a
never-grown engine (UNSOLVED by construction, 1.1) is reported separately and does NOT count as this arm's red.

Red 2, SOLVED arm. A stream and seed on which the predicate reads SOLVED at one or more refits (previous held-out accuracy strictly above the larger floor, retained model present), existence only; the structure-free SOLVED rate is printed beside it for description (4.0). Expected observation: the engine refuses growth at the pre-fit ask, costs no fit, still appends its measurement-only trajectory row, and grows no unit.

Red 3, re-grow arm (the weld-shut red) (OD-14: RULED, READING UNTIL FROZEN; OD verdict OD-14). After a refusal in the SOLVED arm, a later refit whose previous held-out accuracy is not above the larger floor
must grow again. This red fails if refusal froze the last trajectory row.
RULING (b): a concatenation into ONE engine, the structured condition first, then the structure-free condition, with the switch placed by rule, the first tick after a refit that read SOLVED and was refused,
not by a chosen tick. It states the non-stationarity using only the two conditions of 4.0 and two drive calls (171-180); two streams with the same k_modes share the feature map (83-99). (a) needs a schedule
the stream does not have; (c) may never show the sequence, and a red that may not occur is not a constructed red (929). The switch rule guarantees the precondition and chooses no number. Because the slice follows
the switch quickly (J6, 2.1), the horizon after the switch is one further full buffer (9.2), with the actual tick taken from the run.
The red asserts, in this order: (1) control, each refused refit with a retained model appends exactly one trajectory row; (2) at a later refit whose previous row is at or below the larger floor, the pre-fit
ask admits and the fit runs, with that row's accuracy, both floors and tick recorded. It does NOT assert adopted units: on structure-free rows the fit may add nothing.
The red's own reachability: a MUTANT that skips the measurement-only append must make assertion (2) fail. Without that mutant a pass shows nothing, since a noisy strict predicate could re-open by chance.
Disclosed: one transition at the join pairs the last structured percept with the first structure-free category. A second structured stream with a different permutation seed is named as a possible pre-data
amendment, not required.
Not verified: that a SOLVED refusal occurs on the structured condition within the horizon; if it does not, that is a null on the stream, routed by section 8 (OD-12), and it HOLDS the disposition "the
measurement-only branch is broken".

Red 4, bypass (first buildable commit). A never-grown engine given a refusing slot must grow nothing. On base it grows, because the gate consult needs an existing model (R1, 662-666; verdict O1 first commit).
It is a behaviour failure on base, not a TypeError, since the slot is an attribute set after construction (like transition_sink). Expected trace after the fix, PER ASK (code F1; the earlier "no floors row" rested on the early returns, which a slot refusal never triggers): no model and no trajectory row in every case; the floors row depends on the registered position (1.3): pre-fit ask under OPEN-1 option (a), no floors row; pre-fit ask under option (b), one floors row; post-fit ask, always one floors row.
This red also covers "first growth is inside the rule" FOR THE PREDICATE AND THE LABEL: the first batch of a never-grown engine is subject to the slot's predicate and label. For the BUDGET it covers nothing ONLY under the every-buffered-transition rule of PC-3 (the first episode's allowance is then vacuous when the episode is one refit, 3.3); under the refit_holdout rule the first batch has a budget component that would need its own red (method N1); that disclosure (P8 item 4) is repeated here (method finding 8). Control: the no-slot byte-identity tests.

Red 5, reds from the verdict's build order step 6:
* 5a. A turnover while the predicate reads solved draws no budget.
* 5b. A fresh process folds the same budget (restart persistence of the allowance and spend, 3.9), AND asserts the boundary property chosen at OPEN-11 (a restarted engine opens its next episode at the same transition as an uninterrupted one, or the disclosed re-phase and how the open episode closes; method 16 a, stats C4 b).
* 5c. First growth is inside the rule for predicate and label (covered by red 4); the budget part is vacuous for it and is not claimed (under the every-buffered-transition rule only; PC-3).
* 5d. record_attempt(solved=True) and set_state SOLVED on the standing problem are refused. On base the WRITERS are record_attempt (growth_loop.py:259-260) and set_state (262-264), re-read; 206-207 is only the fold that reads an attempt row as SOLVED (code F6). The refusal sits at the writers or in the standing family's own rule, and the red asserts that no SOLVED row reaches the store, so it is a behaviour red on base.
Proposed test file for the pause reds: tests/test_standing_problem_pause.py in the GAP4 lane worktree (a proposed name; the lane may keep its own).

Red 6, no-slot control (not the method itself). An engine with no slot attribute is byte-identical to today (verdict O7, build step 2; tests/test_grower.py byte-identity tests).

Red 7, the budget red. Section 8 (re-aimed at cumulative binding, 3.5a).

Red 8, post-fit refusal restores state (code F4, new). After a refused POST-FIT batch, len(self._placement) equals the retained model's unit count and the entries are unchanged, and self._pruned is restored, and self._model is still the retained model (the refused model was not adopted at 769-770; code C4); for a never-grown engine _placement is empty. Control: the no-slot byte-identity tests (red 6). Mutant: a refusal that skips the _placement restore must fail the red (the red's own reachability, as for red 3).

Instrument control, failing in the WRONG direction (method finding 10 b, new). If the peak = 1.0 control on a qualifying seed does NOT yield a held-out accuracy above both floors, the harness or the floors computation is impugned. That blocks the red 1 and red 2 READINGS as well as the deletion routing, which is HELD (section 10, row 8).

Restart pair scope. The restart tests are Brain-level (tests/test_brain_growth_restart.py) and, under the verdict's J6, no Brain holds a GAP4 ledger before plan step T2. They assert unit, placement and census
equality between parent and child (202-206, 277-284), can skip when the parent never grew (187, 258), and do not assert a continuation equal to an uninterrupted run (J9). The expectation is split:
* Now: engine-level labelled growth on a throwaway home with an explicit Ledger (reds 1 to 5).
* Now: the restart pair's growth-reaching arm on the None-arm (unlabelled) path, since no ledger is held.
* At T2 only: the labelled restart.
Section 10's "restart pair still skips" row names the path it checks.

## 5. Flip-rate report (OD-10: RULED (a), READING UNTIL FROZEN; OD verdict OD-10)

For the two conditions of 4.0 (and a recorded copy of the default stream if one is run, throwaway home only), report how often the predicate changes reading between consecutive refits:
* the count of refits, the count of refits that read solved, the count of consecutive-refit changes (solved to unsolved and unsolved to solved separately), reported per seed and pooled;
* the unmatched readings of 1.5, counted separately and not as flips;
* the held-out slice size per refit, taken from the run, not assumed;
* two NEW per-refit records, units added and units pruned (OD-7; they do not exist today, 1.4), written on both branches;
* it does not pick a margin and does not claim the strict predicate is stable or unstable. It reports. It carries no threshold word such as "high" and no word that sounds like a test result (significant, exceeds, confirms). Each condition has its own precision target and its own count (9.2).
The report is a one-shot descriptive report with a precision target (9.2). NO FLIP-RATE VALUE OPENS, CLOSES, BUILDS OR DELETES ANYTHING under this document: the debater's routing (an interval wholly above a
line opens a margin amendment) is STRUCK as a trigger. A margin amendment is opened only by its own dated decision and then carries a tested endpoint with the full P1 fields. The report may still describe
where its interval lies against the reference line of 9.2. A reading with few refits per seed is reported as such. The report feeds OD-7 only as information.

## 6. Placement constants and stacking (O3)

6.1 Declared, not measured. The default path calls the labelled-placement function itself with roles None, region the literal "cortex", and today's seed, (seed times 1,000,003) plus the count of units before
the fit (verdict O3 item 1; neurogenesis_engine.py:733 re-read by this lane: the existing call is place(count, seed=(self.seed * 1_000_003) + n_before), so the seed expression matches and its HYPOTHESIS tag is lifted; roles None and the region literal "cortex" are this design's declared assignments for the new call, not in line 733). It does not reuse the taught admission, whose seed block and role derivation differ (growth_loop.py 446-448, 459). Depth,
layer and sign therefore stay as today's draw. The site, centre and density are DECLARED assignments, not per-unit tissue measurements; no source for "where error builds up" exists yet (design, section 2).

6.2 Burned ids. Ids are drawn for the whole batch the fit added, before the prune, as today's call is. Units pruned in the same refit are never born, so the id sequence has gaps, and the disc radius is
computed from the pre-prune count, so the declared density describes the added batch, not the adopted one (verdict O3 item 1).

6.3 Stacking is DISCLOSED, not engineered away. Every batch is placed around the same fixed centre with a radius from that batch's count alone. After k equal batches at one centre the local density is k times
the declared density (hand-computed by the first verdict's debaters from placement.py 525, carried here, not run). The taught path stacks the same way (growth_loop.py 450-462). Birth rows are immortal
(growth_loop.py:278), so this disclosure must stand in the frozen version of this document BEFORE the first labelled batch reaches a durable lake. The position has no consumer yet (HYPOTHESIS: no consumer
outside the gate's own check).

6.4 The density VALUE (OD-2: RULED (a), MEASURE FIRST; READING UNTIL FROZEN; OD verdict OD-2, J8). Correction 7 (r4: "the only value found" was WRONG, code F8): the values found are FIXTURE_DENSITY = 2.7e4 (tests/test_unit_label_gate.py line 19, carried from the code panel) AND the same 2.7e4 passed inside src by growth_loop.py main() at 1234-1236 with the comment "fixture values" (re-read). They are labelled fixtures and, in the source that cites the figure, a PROJECTION (g4-wiring-prior.md:427-429 labels 2.7e4 a "Projection"; a hand-divided figure, 427-428), not a measurement. G4 Part B's record is NOT WRITTEN
in int3: tools/g4_partb_campaign.json is absent; g4-wiring-prior.md:696-697 says "The first Part B RUN waits for the lead's written go" and 767-768 "Not yet built" for the record writer; the later
addendum (781-785) says the writer and CLI were then built and names no other record path. A record on another branch was not checked. The record's field density_per_mm2 is a TABLE, pooled and per band
(h01_partb_tangential.py:921, 959-967), while the placement call takes one finite number and has no default (placement.py:500, 505-508).
RULING (a): G4 Part B's record owns the value; no production call site may carry a density yet; tests keep the labelled fixture on throwaway homes only. P2: one owner for the number; a second source would
duplicate it (placement.py:500: "The density has NO default: G4's Part B records it"). A projection written into an immortal birth row could not be corrected. The instrument exists (tangential_density) and its
run is gated by Part B's own go (696), which this document cannot give. The decision row must also name which table entry is read, pooled or a band, because the call takes one number; with roles None and the
literal "cortex" the pooled entry is the natural reading, but that is the row's to state, not this document's.
Status: projection, record not written, BLOCKS PLAN STEP T2 ONLY. Nothing here blocks steps 2 to 7 of the build order. Red added at verdict step 5 (growth/grower.py): a non-test call that passes a density
without a named record reference is refused. "Non-test" must be DEFINED BY NAME or this red would catch growth_loop.py main() (1234-1236, re-read): the exempt set is OPEN-13 (options: tests/ plus named self-check entry points; or move main() onto the named-fixture reference).
Not verified: a Part B record on another branch; whether Part B's go has been given since.

6.5 No ninth label field and no new row kind for the placement rule now: a new row kind would add to the live writer set, which is the deferred C7 choice (verdict O3 item 3).

## 7. Interim behaviour, restore, and scope

7.1 The rule is keyed on "a ledger is held", never on "is this the live home" (verdict O7). No ledger held: today's path, unchanged, units counted as unlabelled, debt rows open, census red standing.
Ledger held: labelled growth under the standing problem. No interim refusal is built. The behaviour of the live Brain changes once, at plan step T2, which this document does not cover. Refusing default
growth on the live home remains an owner-typed option to be re-put when T2 is designed.
Disclosed conflict: P4d's gate text (POLICIES 618, as read by the review) says an unlabeled unit is refused. Under O7 the None arm keeps growing unlabelled units on every Brain until T2. This is an interim
conflict with that text, stated here, and now ROUTED (method finding 12): it is an item of the orchestrator's step-2 list (section 12) and of freeze condition 6 (section 11), so it has an owner and a date. (r4 also said it was on the owner-question list beside OD-13; 8.3's owner question names only the pause, so that clause is dropped in r5, method N3. The other fix, adding the 618 conflict to 8.3's owner question, was not taken; it is listed in section 17 for the orchestrator.) The text itself is not resolved by this document.

7.2 Old units: option (a), legacy, now. A closed legacy count is owed (verdict O4). Recording it takes one lake row, which is a writer-set matter (C7 choice). Therefore 7.2 needs a lake write and the C7 choice,
and is NOT part of any run under this document. It is noted only because it bounds the cost of growth in the interim. It is outside the standing problem's predicate and budget.

7.3 Scope limits. No claim here that the default NGSNN record already admits at the grown-code admit point (design 2c; it needs plan step T4). GAP4 does not close T115. The two row-growth debt rows stay and
the gate's report keeps stating that the sentence is false while they stand. Commits 2 to 4 have no production caller until T2, so they are infrastructure under a dated P3 exemption naming T2 (verdict O5). r3 wrote "dated" but wrote no date and no fallback (method findings 17 and 18). r4 registers what the row must carry; the orchestrator writes it (OPEN-14). WHAT IS EXEMPT: the admission slot attribute (reachable on every engine and charged by nothing until a slot is set: "reachability is not charge", P3 as cited by the method panel, carried, POLICIES 292-293 not re-read here), the standing family's opening rule, the admission body, and the restore member of 1.5 (d). ROW FIELDS (carried from the method panel, citing POLICIES 291: region, reason, owner, date, expiry): reason "awaiting T2 (a prerequisite)"; owner, date and expiry are NOT supplied here. RETIREMENT TRIGGER if T2 never lands: a named date after which the slot is re-panelled for retirement under P2 and P3 disposition 2 (the date is OPEN-14). The instruments of build step 7 (control, flip-count, pilot) are benchmark harness (P3 280-281 as cited by the method panel) and need no charge; they are listed as such so the dormancy census does not read them as unwired builds (method 19).
THE EXEMPTION CEILING (method 18): this lane searched by keyword only. tools/region_charge_floor.json carries "floor": 8, "RAISED 7 to 8 by the measured census" (lines 2 and 5); that is a REGION CHARGE floor, and this lane did not establish that it is the exemption ceiling P3 means. dormancy_gate.py defines EXEMPT at line 130 and the disposition names include "scale-retest" (line 25). Whether a new EXEMPT row for the GAP4 slot touches a ceiling stays HYPOTHESIS until a reviewer reads the gate's ceiling logic; raising a ceiling is an owner-visible admission (POLICIES 291-292, carried). This is a freeze-relevant unknown (section 11) with a cheap read, not carried silently. All runs are on throwaway homes. No live lake write, no daemon start, no landing, no push, no brainstem edit. Any phrase in this document
about "the real default stream" means a recorded copy of percepts on a throwaway home.

## 8. The constructed budget red, the deletion rules, and the null-scale axis

Two cases are kept apart, because the P8 null-scale amendment (POLICIES 946-983; items 1 to 3 and 978-983 re-read by this lane) treats them differently.

Case (i), a criterion that cannot go red at all (P8 item 1). It is deleted, not weakened. The structural argument for why it cannot go red is written down and checked: the argument owes its own check (amendment, POLICIES 978-980). FOR THE BUDGET the argument must be CUMULATIVE (3.5a): per-batch arithmetic is not a structural argument.

Case (ii), a null on a measured attempt set. It is recorded as a NULL-RECORD (0.1, the gate's own line) with its scale. Deletion waits for one re-test at least 10x larger on the named axis, and only a POWERED null can be the null that re-test asks for (8.4). The pre-registration NAMES the axis and the attempt set before the run.

### 8.1 The axis (OD-12: RULED (b), READING UNTIL FROZEN, A DISPUTED AXIS; panels confirmed (b) with conditions; the unit of count and buffer_cap are in PANEL CONFLICT PC-1)

RULING (b) of the OD verdict, kept as the judge's reading: the axis is STREAM LENGTH, as the count of chances, for both criteria; (c), seeds only, is refused as THE axis. "A disputed axis is decided by the author with a panel review" (POLICIES 958-959, re-read); the three panels read it.
AGREED BY ALL PANELS THAT SPOKE (folded):
- (b) is confirmed for the predicate: more ticks is the learning-rule axis the amendment names (958), and the count of refits on a longer stream is in effect that axis (stats C1 b, method 13, code D).
- The 10x re-test must keep "Same endpoint, bar and control" (959). A longer stream on the same engine and streams does.
- Refusing "seeds only" as the axis is about the bar staying fixed, not about seeds adding nothing: seeds may be added to reach 10 times the chosen count, provided endpoint, bar and control stay the same (stats C1 c, method 13 d).
- A peak grid opened after a NULL-RECORD (4.0) changes the stream and so the control. It can NEVER count as the 10x re-test (stats C1 d).
- The structural argument (3.5a, 8.2, J2) is written and checked BEFORE the first budget run; if it holds, more ticks can never construct the red and the 10x re-test would be a ritual (method 13 c).
- For the budget, chances are a rare-event count on a fixed stream: a 10x re-test there mostly tests how rare a bind is, not whether an ability appears at scale (stats C1 b). That is why the structural argument comes first.
- The RETEST-RECORD takes axis=units or axis=ticks only (null_scale_gate.py:17, re-read). A re-test of stream length is recorded with axis=ticks (method finding 2), with the candidate counts of PC-1 recorded beside it.
DISPUTED (PC-1, not picked): the unit of count (refits; seeds times turnovers; eligible chances); whether buffer_cap, a units axis, may be used for the budget; how the 10x is measured. OPEN-12 holds the choice. r3's reason for refusing buffer_cap ("the turnover stays at 60 while the fit's bound grows, which changes the criterion's bar") is therefore NOT repeated here as settled: ng_snn.py:152 (re-read) shows the allowance as refit_holdout does not move above 180 rows, which the method panel did not weigh, while whether the allowance is the criterion's bar is the open reading. The remaining r3 reason, that the claim is about the default engine, whose buffer_cap is 1000 (neurogenesis_engine.py:387, re-read; the default Brain passes none, brain.py:1570-1578, re-read), stands as a reason and is not claimed to settle PC-1.
STRUCTURAL CASES split off first (case i): the first episode when it is a single refit (3.3), ONLY under the every-buffered-transition rule; HELD with PC-3. r3's split-off of "any turnover at a full buffer with 692 or more inherited units" is STRUCK (3.5a failing case); it may return only with a cumulative argument that covers prune churn.
Units the fit wanted, the allowance, the inherited-unit count and the tick are recorded per attempt as covariates.
Not verified: GrowthStop._decide; candidate_lifecycle; whether demand rises with k_modes.

### 8.2 The budget red (red 7)

Owed BEFORE the budget rule lands. Construct an EPISODE in which CUMULATIVE adoption across its refits would pass the episode's allowance, and observe the whole-batch refusal at the refit where spend plus batch passes it (growth_stop.py:202, re-read). With a full 1000-row buffer the allowance is 60 while one fit's bound is 752 less the units held at that fit (J1; 752 re-checked: 940 minus 188, ng_snn.py:422, 525, 527 re-read; hand-computed). The per-batch design of r3 (a batch above 60 from one fit, inherited count below 692) is KEPT as one way to reach binding, not the only one (code F3): a second way is cumulative adoption over the episode's refits with prune churn freeing room (3.5a failing case). The attempt design targets a LATER episode (3.3), a buffer fill near full, and records per refit the room, the units adopted and the units pruned.
J2 (delta = 1, patience = 48, eps_tol; neurogenesis_engine.py:715 and ng_snn.py:392, 414, 528, 548-549, 573-578 carried, 584-586 carried) still enters the design: the fit can stop itself long before its bound. The engine passes eps_tol = 0.28 (neurogenesis_engine.py:395, re-read), not the NGSNN default (code A20). So a batch above 60 from one fit needs held-out gains that keep arriving past 60 added units; whether that happens is HYPOTHESIS and needs a run. This is a CANDIDATE STRUCTURAL ARGUMENT that must be examined BEFORE the run, and it must be examined against CUMULATIVE adoption, since an argument about one fit does not cover an episode.
Controls owed first. (1) A control that the post-fit whole-batch refusal fires at all: a test-only planted allowance below the batch size, a control that is not the budget rule itself. If this control fails, the routing is HELD. (2) The written structural argument for why the budget could not bind (cumulative), if the red is not constructed, read against J1, J2 and 3.5a.
The attempt log (streams, seeds, the unit count the fit wanted, the transition count, the inherited-unit count, per-refit room, adopted and pruned) is part of the record. This red needs a run, so it is not claimed by this document.

### 8.3 What a failed budget red removes (OD-13: RULED (a) for the form; THE OWNER QUESTION STAYS OPEN; READING UNTIL FROZEN; ground widened, VC-4)

Readings:
* Red constructed and the refusal observed: the budget rule stands as written.
* Red not constructed on the pre-registered attempt set: a NULL-RECORD if the search was POWERED (8.4), otherwise INCONCLUSIVE and nothing is deleted. A powered measured null leaves every live path at once (POLICIES 963-969; before T2 it has none) and waits for the one 10x re-test (8.1). Only a checked STRUCTURAL null (cumulative, 8.2) removes the form at once.
RULING (a): a failed budget red removes the TURNOVER FORM ONLY. "Pause at a budget (owner decision)" (POLICIES 577, re-read) is the owner's rule; the turnover form is a session invention and carries P8's debt itself ("deleted, not weakened" applies to the invented criterion, not to the owner's rule it serves). GROUND, both written (VC-4): the OD verdict rested this on the tag at 577 and on 600 BY ANALOGY, because the never-delete list at 600 ("A measured null never deletes an owner-drawn part", re-read) names the two networks, the reservoir and the return path, not the pause (J9). The method panel and the code panel add that POLICIES 982 is general: "Owner-drawn P4d parts are never deleted on a null; they still get a NULL-RECORD" (re-read), and 577 tags the pause "(owner decision)" inside P4d, so on their reading the pause is covered DIRECTLY by 982 read with 577. r4 keeps "by analogy" as the conservative wording, adds the direct ground, and adds what 982 requires: IF the budget null fires, the pause itself gets a NULL-RECORD too (stated in 0.1's layout). The ruling is unchanged.
What feeds the stop rule once the form is gone: should_grow_problem refuses an unobserved problem and tests spend plus batch against the allowance (growth_stop.py:198-202, re-read; method S1 and code A37 agree). With no form, the standing family makes only the pre-fit ask, observed with spend 0, allowance 0 and batch 0, which reads 0 <= 0 and so reduces the one stop rule to the predicate (hand-computed, method panel); the post-fit ask does labels only. No large stand-in allowance is fed: a value that can never bind would be a criterion that cannot go red kept under another name. This document states plainly that P4d's pause is then UNBUILT for this family until the owner answers.
OWNER QUESTION (stays an owner question; not decided here): was the pause meant for posed problems only, or does it also bind the standing family? Overturned to (b), the pause criterion for the standing family pending owner word, if the owner says the pause was meant for posed problems only.
Not verified: the owner's intent for the standing family.
If the null fires: verdict step 6 splits into the predicate half (buildable) and the budget half (waits).
If the predicate has no reachable red AND green on the harness stream (case i, once the structural argument is written and checked, or case ii after a POWERED null and its 10x re-test), O2 (no default growth until a problem is posed) becomes the live question for the default path; the verdict names it the fallback.

### 8.4 Power for the two searches that can produce a deletion (new; stats B6, method finding 3; POLICIES 980-982 re-read)

r3 said "none claimed beyond existence on the recorded seed". That fits a deterministic behaviour check, which cannot be null on a recorded seed. It does not fit the two outcomes that ARE searches: "only one of the two readings is reachable" (predicate reachability, which can send O2 back to the owner) and "budget red cannot be constructed" (budget binding). POLICIES 980-982: "An underpowered result (mde above the claimed effect) is INCONCLUSIVE, not a null, and licenses no deletion at any scale until a run with enough seeds (power .8 for the claimed effect) is done; only that run can be the null whose 10x re-test item 2 asks for." r3 registered no claimed effect, so item 4 could not be applied and every first null would have been INCONCLUSIVE.
REGISTER BEFORE DATA, for each of the two searches:
(a) r*, a rate of interest in events per effectively independent chance, with its derivation or as a disclosed session call. NOT SUPPLIED HERE: OPEN-10.
(b) mde = about 1.6 / M_eff for a zero-event search (power .8; ln 5 about 1.609; hand-computed, OD verdict, stats and method panels). About 3 / M_eff is the one-sided .05 upper bound and is reported, not used as the mde.
(c) the rule: the zero-event result is a NULL if 1.6 / M_eff is at or below r*, and INCONCLUSIVE otherwise. INCONCLUSIVE means: nothing deleted, no 10x re-test owed, no basis for returning O2 to the owner, the routing stays as it was, and the next run is a new registered block (section 10 column).
(d) M_eff in effectively independent units, as the PC-1 outcome defines it. Until PC-1 is ruled, the candidate counts are recorded side by side (0.1) as covariates, and the mde= field is not written from any one of them.
Scale check for the budget search (hand-computed, stats panel): after the fill, the registered horizon holds 1000 percepts, which is about 16 complete 60-row turnovers per seed (1000 / 60 is about 16.7); the first episode is excluded (which episode is "post-first" depends on PC-3, stats N1) and only turnovers that read unsolved count. So the existence block's seed count limits how small an r* the search can reach. That block is sized AGAINST r* (OPEN-10), not by habit.

### 8.5 Dormancy and landing (new; method finding 4, stats C9; POLICIES 963-969 re-read)

A measured budget null also requires, if the turnover-form code is ever on a branch that lands: a dormancy_gate.EXEMPT entry of disposition "scale-retest" naming the NULL-RECORD with since = the arc's base on origin/main. "The entry expires before the next pushed arc": from then on every battery stays red until a RETEST-RECORD or a checked STRUCTURAL argument exists (POLICIES 965-967). This applies even with no production caller, because the code exists in a tree that is pushed (HYPOTHESIS as to whether a GAP4 lane commit is pushed before T2). The 10x re-test's attempt set is therefore to be pre-registered once OPEN-12 is ruled, before any budget-half run (step 10), so that a budget null does not red every battery after the next push while a re-test is designed. An attempt set whose axis and unit are open is not pre-registered, so r4's word "NOW" is withdrawn (method N2). The attempt set is not needed for the freeze; it is named so landing cannot miss it.

## 9. Sample size (P1)

Policy fields (docs/POLICIES.md, P1 amendment items 1 to 3 and its gate specification, as carried from r1): the measured SD the target comes from, the effect the claim needs, the fixed-sample target at power .8 after the pre-registration's own multiplicity correction, the looks or the one-shot reason, the spending function, the futility bound and the cap. Every field is stated below. Values this document cannot supply are OPEN fields (A.4); none is taken from any pilot mean.

Gate note (code F11, corrected). sample_size_gate.py reads a one-shot line only if it states a reason of six words or more and is not negated (carried: 33-35, 103-109, 327-334). The gate passes a section if ANY line has an un-negated one-shot claim of six words or more, and section 9 already contains every word in its FIELDS list, so the gate passes WHETHER OR NOT the proposed reason line is present. Four table cells ("Not needed under a one-shot count", "NOT OWED under a one-shot count", "Not applicable under a one-shot count") match the negation pattern and are harmless only because other lines pass. So THE GATE'S PASS CARRIES NO EVIDENCE about this section's adequacy: the panels, not the gate, are the check on substance (instrument first: it cannot red here). A freeze needs a line the gate reads as a freeze marker (carried: FREEZE_RE at 111-113, for example "Status: FROZEN" or "Freeze commit <sha>"); no line of this file matches, which is correct for a draft. It scans git-tracked repo files, so this ticket file is not gated until a copy lands under specs/**/evidence (HYPOTHESIS that it will be gated then).

### 9.1 What is a statistical claim here and what is not (OD-10: RULED (a), READING UNTIL FROZEN)

* One-shot existence demonstrations (reds 1 to 8 as run, and the no-slot byte identity). These are deterministic behaviour checks on a seeded stream, not estimates. Under P1 item 3 a fixed count is permitted for a one-shot run with its power stated before data. The stated claim is existence on the recorded seed; it says nothing about how often. Non-reproduction on any further seed is reported, not discarded. EXCEPTION, new (8.4): the two outcomes that are SEARCHES (predicate reachability, budget binding) are not covered by this sentence; they carry the power statement of 8.4.
* The existence block (new, stats C6). Its size is registered before data (OPEN-8). Every seed in it is run and every result reported: "reached on k of n seeds", with no stopping at the first seed that shows a red. The qualifying seeds for the peak = 1.0 control (start-mode cycle length 2 or more, computable from the seed) are fixed as a RULE, "the first q qualifying seeds of the block in ascending order", with q registered (OPEN-8), so seeds cannot be chosen after the fact.
* The flip-rate report (section 5) is a ONE-SHOT DESCRIPTIVE REPORT with a precision target and NO multiplicity correction. r2's wording "up to 3 endpoints" stays REMOVED. Why: the verdict asks for a report; P1's correction is "across endpoints" of tested claims (186) and there is none. The report has two conditions, two flip directions and per-seed and pooled figures, all descriptive (stats C7). The precision target applies to each condition separately, and each condition has its own count. The claim that will carry an error rate is the margin amendment, which owes its own P1 section if it is ever opened (1.4). No flip-rate value opens, closes, builds or deletes anything (section 5).
* FRESH-SEED RULE (stats C3, method 15 b, code ii 2). Any later TESTED claim, for example the margin amendment of 1.4, uses a fresh, disjoint seed block registered in its own amendment, never the pilot's or the main report's seeds. Reason: 1.4 names as the preferred future margin a quantile of accuracy minus the larger floor on the structure-free condition, which is exactly the data the report collects; the report may inform the decision to open an amendment, so its data cannot then test it. Otherwise the descriptive report becomes an unregistered first look.
* No claim in this document compares the two arms' accuracy. If a later amendment adds such a comparison, it owes its own section here.

### 9.2 Field table

| P1 field | state in this draft (rulings READING UNTIL FROZEN) |
|---|---|
| measured SD the target comes from | RULED (OD-3): (b) a pre-registered pilot, carrying its ACROSS-SEED SD ONLY (never its mean); (c) for the existence checks, with the reason of 9.1. P1 amendment item 1 allows a prior run's paired SD or a pre-registered pilot (184-185). The unit of analysis is the seed: consecutive refits share 980 of 1000 buffered rows at a full buffer (20 new rows per refit, hand-computed, OD verdict, from 386-387), so a per-refit SD would be too small. The bound "an SD of a rate is at most 0.5" is a sanity ceiling, not a measured SD. PILOT ENGINE (ruled at OD verdict 142-144, re-read, and MISSING from r3, stats B1 b): the GATED engine, slot set, predicate active, default constructor values, explicit Ledger, throwaway home; THE SAME CONFIGURATION IN PILOT AND MAIN. An ungated engine fits at every refit and is a different process from the one the report describes, so the pilot runs after the predicate half of the pause exists in the lane (section 12). Pilot shape: both existing conditions (4.0), each needs its own SD; one number per seed and condition; SD across seeds; the main count is computed from the UPPER confidence bound of the pilot SD; pilot seeds are not reused. WHAT THE PILOT PRINTS (stats B3), registered exactly: the condition, the number of seeds, the across-seed SD, its registered upper bound, and the count the formula gives. NOTHING PER SEED, and no per-seed flip count or refit count, because those would let a reader work out the mean. r3's "the SD and the counts" is replaced by this list. Disclosure, carried WITH A CORRECTION by this lane: the stats panel wrote that "a very small SD reveals that the mean is near 0 or 1". For per-seed rates in [0, 1] the spread is limited by the mean, SD squared is at most m(1 minus m), which means a LARGE SD confines the mean away from 0 and 1, and a small SD does not pin the mean (hand-reasoned, this lane; HYPOTHESIS that it matters here; the panel is asked to confirm the direction). The printed SD therefore leaks at most that band. Instrument red (r3's line kept and widened): the printed output contains no mean and no per-seed value from which the mean could be derived. The pilot's own seed count is the one count that cannot come from an SD: a disclosed session call with its stated relative standard error, about 1 / sqrt(2 (n minus 1)) (normal approximation, HYPOTHESIS near rates of 0 or 1; stats panel's example: n = 10 gives about 0.24, hand-computed). OPEN-7. |
| effect or precision target | RULED (OD-4): (a) a confidence-interval half-width on the mean per-seed flip rate BELOW 1/6 per refit, used as a precision target only. (b), a difference between arms, is refused. Derivation (OD verdict, hand-computed; the harness cadence of 20 percepts per refit confirmed at neurogenesis_engine.py:171-180, 386, 594 by the stats panel, carried): the turnover is 60 new rows at a full buffer and a refit comes every 20 ticks, so 3 refits per turnover; one flip per turnover is 1/3 per refit; an interval that cannot hold both "no flips" and that reference has half-width below 1/6 (3 refits per turnover and 1/3 and 1/6 re-checked by the stats panel). Disclosures owed: the reference comes from two values the source itself calls CHOSEN (J9), at one buffer size and the harness cadence only; the live brain interleaves wake and sleep in blocks, so the figure is not a claim about the live cadence. Confidence is low. Each condition has its own target and count. |
| fixed-sample target at power .8, after multiplicity correction | Under OD-10 (a) there is no multiplicity correction; the target is the sample size that achieves the half-width. Computed only after the pilot, by the registered formula below. |
| looks, or the one-shot reason | RULED (OD-5): (a) one-shot fixed count for the flip-rate report after the registered pilot; one-shot for every existence check. Answer to the amendment's "Sequential where runs allow" (187): the sequential machinery is defined for a tested claim ("a named alpha-spending boundary per look", "stops only at a look and only on a written boundary", 187-189); nothing is tested here; item 3 permits "a fixed count only for a one-shot run, its power stated before data" (195). Stated IN SO MANY WORDS (method 15 a, code ii 1, stats C3): "assurance .8 that the realized half-width is at or below 1/6" is OFFERED IN PLACE OF item 3's power statement, as a disclosed SESSION reading of item 3 and of item 1's "power .8 (P8 item 4's bar)" (186). Proposed gate line: "one-shot descriptive estimate with no stopping boundary because nothing is tested" (six words or more, still states SD, effect and target). THIS READING OF LINE 187 IS A SESSION READING AND IS NAMED FOR THE PANEL. |
| spending function | RULED (OD-5): none. Not needed under a one-shot count. |
| futility bound | RULED (OD-5): none. Not needed under a one-shot count. |
| cap | The cap is the fixed count. Assurance .8 is a disclosed session call. THE CAP VALUE, new (stats B4, VC-2): the main count is the formula's value, NEVER ABOVE a cap computed BEFORE any data from the sanity ceiling (an SD of a rate is at most 0.5), with the formula's own quantile; value OPEN-9. A zero or degenerate pilot SD gives the cap, with no discretion (replacing r3's "the panel decides"). |
| seed set or block size | RULED (OD-8): one fixed count per condition, computed only after the pilot by a dated pre-data amendment, by this FORMULA, registered now: count = the smallest whole number at or above (z_q times SD_upper / w) squared, where w = 1/6 (OD-4), z_q is the quantile of OPEN-5 at the level of OPEN-3 (renamed from q in r5, because q is also the number of qualifying peak = 1.0 seeds in 9.1 and OPEN-8; stats N2), SD_upper is the bound of OPEN-4 from the pilot's SD, the whole is capped at OPEN-9, and the .8 assurance is carried as OPEN-6 says (formula only, nothing computed here). The formula must use the SAME interval the report will compute (stats B4 c: at the counts this design is likely to produce, a t interval is wider than a normal one, qualitative, HYPOTHESIS as to size). THREE DISJOINT CONTIGUOUS SEED BLOCKS registered before any run: existence demonstrations, pilot, main report; none inside 9000 to 9999 (SEED_BLOCK = (9000, 10000) at growth_loop.py:435, carried from the code panel A34; the avoidance costs nothing). Bases and sizes OPEN-8. Stream seed and engine seed vary together and both are recorded (engine default 7). Per seed, with no exclusion: the permutation's fixed-point count (J4) and the slice size from the run. HORIZON, the same in pilot and main: fill the buffer, then one further full buffer of transitions (1000 plus 1000 = 2000 percepts, about 50 refits after the fill, hand-computed, OD verdict, from 386-387), with readings counted only once the buffer is full; it meets a floor of at least 7 post-fill refits (step no coarser than 1/6, hand-computed, OD verdict). Seeds come from the measured variance by power, never "8 seeds" by habit (owner, 2026-10-23, as recorded in project memory). The post-pilot amendment does NOTHING but put the printed SD_upper into the frozen formula; the pilot instrument itself prints the resulting count (stats B4); the amendment carries a freeze marker the gate reads before any main-report seed runs (carried from the code panel i). |
| PRECISION TARGET MISSED (new, stats B5; P1 item 3, POLICIES 195-196) | Assurance .8 means the realized half-width can exceed 1/6 about one time in five, by design. Registered: if the realized half-width in a condition is above 1/6, that condition's report is labelled "precision target not met (INCONCLUSIVE as an estimate)". NO SEEDS ARE ADDED to it: adding seeds after seeing the interval is a look the design never registered (189-190). Any further run is a new registered seed block under its own dated pre-data amendment. |
| simulation guard | NOT OWED under a one-shot count, and said so. Owed (a planted null and a planted effect of the claimed size run through the boundaries, 198-200) only if OD-10 becomes (b) or a later amendment attaches a tested margin decision. |
| futility or cap without crossing | Not applicable under a one-shot count. |

Overturn conditions (OD verdict): OD-5 and the simulation guard are overturned if OD-10 becomes (b), or a later amendment attaches a tested margin decision: then looks, a boundary, a non-binding futility bound, an inflated cap and the planted-null and planted-effect simulation are all owed.
Reading (i) of freeze condition (3), "formula registered, count by a dated pre-data amendment": all three panels AGREE with the structure (a count that follows from a registered formula and the pilot's upper SD bound is "derived, never habitual", 181) and say condition (3) is NOT MET until the open inputs stand in the frozen text. r4 registers the formula and names every input as an OPEN field (OPEN-3 to OPEN-9); condition (3) is met only when those are filled in the frozen text.
Instrument (throwaway home, GAP4 lane), red first: a planted trace with a known flip count returns that count, the printed output contains no mean and no per-seed value; a planted engine for the two NEW per-refit records (units added, units pruned) returns the planted counts on both branches.

### 9.3 Honesty guard restated

No look may be added after data without a dated, pre-data amendment; seeds added after an unregistered look void the reading. The pre-registered disposition of a null here is a causal claim in the sense of the project's rule: each row of section 10 names the instrument control owed BEFORE the run. If that control fails, the null impugns the stream or the plumbing, not the named cause, and the routing is HELD.

## 10. Dispositions (what each outcome means, stated before data) with the positive control each owes

Each row now also states its INCONCLUSIVE outcome (stats C8): what a result below the registered power or precision allows. In every row an INCONCLUSIVE result deletes nothing, re-opens no owner question, and leaves the routing as it was.

| observation | the cause the disposition names | control owed BEFORE the run | disposition | INCONCLUSIVE outcome |
|---|---|---|---|---|
| 1. reds 1 and 2 both observed (red 2 is existence only; the structure-free SOLVED rate is printed beside it for description, 4.0) | none (positive result) | the controls in the next row | the predicate has a reachable red and green. This licenses ONLY the pause steps (section 12, steps 8 onward) once the OD-1 decision row exists; steps 3, 4 and 6 do not depend on any red (stats, "what each outcome licenses") | not applicable: existence checks on a recorded seed cannot be inconclusive |
| 2. only one of the two readings is reachable | the predicate | an instrument control showing the harness can produce a held-out accuracy above both floors AND one at or below them, independent of the predicate: the peak = 1.0 planted stream on a seed whose start-mode cycle has length 2 or more (its own cycle-length guard, J5; a cycle of length 1 makes n_cat 1 and the control produces no row, so that seed is refused, not read as a null) against the structure-free condition; plus a check that the slot reads the floors row matched by tick (a planted floors row). If a control fails, the null impugns the stream or the plumbing and the deletion routing is HELD | NULL-RECORD (0.1) if POWERED (8.4); deletion only under section 8 (case i with a checked structural argument, or case ii after the powered null and its 10x re-test on the axis OPEN-12 names); O2 returns to the owner only after that | 1.6 / M_eff above r* (8.4): INCONCLUSIVE; nothing deleted; O2 not returned |
| 3. after a solved refusal a later below-floor refit does not grow | the measurement-only branch | a control that a refused refit with a retained model appends exactly one trajectory row (length check), separate from the re-grow outcome; the OD-14 concatenation so the stream did drop; the mutant that skips the append makes assertion (2) fail | the measurement-only branch is broken; fix before anything else. If no SOLVED refusal occurred on the structured condition within the horizon, that is a null on the stream routed by section 8 and the reading is HELD, not a broken branch. That stream null IS the predicate-reachability search of 8.4 (the SOLVED reading is not reachable on the structured condition) and uses that search's r* and M_eff; without this tie it would have no power rule and would be INCONCLUSIVE by default (stats N4) | a stream null that is under-powered by the predicate-reachability search's r* and M_eff (8.4): INCONCLUSIVE, HELD |
| 4. budget red cannot be constructed | the budget's inability to bind | the post-fit whole-batch refusal fires at all (test-only planted allowance below the batch size, not the budget rule itself), and the written CUMULATIVE structural argument read against J1, J2 and 3.5a (752 bound, delta = 1, patience = 48, prune churn) | NULL-RECORD with scale if POWERED (8.4); the turnover form may be deleted after the 10x re-test; the owner's pause is NOT deleted here and gets its own NULL-RECORD (8.3); the owner question stays open. If the refusal control fails, routing is HELD | 1.6 / M_eff above r*: INCONCLUSIVE; the turnover form stays; the pause stays |
| 5. the flip rate in either arm | none: report-only | none owed (nothing is claimed) | reported only; no margin is added by this document; no threshold word and no test-result word is registered; no value triggers a build step (OD-10) | realized half-width above 1/6 in a condition: "precision target not met (INCONCLUSIVE as an estimate)"; no seeds added (9.2) |
| 6. a restored engine's first refit after an off-refit save | the tick mismatch (J3) | the planted case of 1.5 (a trajectory row with no floors row at its tick), asserted at the first refit that passes the early returns at 641 and 651 | the third named reading refuses growth and measurement continues; a flip-rate count keeps it separate; (d) removes the cause (step 11) | not applicable |
| 7. the restart pair still skips (parent grows nothing) | the parent's lack of growth | (i) confirm the pair runs on the path the arm grows through: the None-arm (unlabelled) path now, the labelled path only at T2 (section 4); (ii) a POSITIVE control (method 10 a): a planted parent that does grow on the None-arm path makes the pair run, not skip | the pair on the None-arm path owes its own growth-reaching arm before commit 3 lands (design, section 6); the labelled restart waits for T2 | not applicable |
| 8. the instrument control itself fails in the wrong direction (peak = 1.0 on a qualifying seed does NOT beat both floors) (method 10 b) | the harness or the floors computation | none beyond the control itself | the red 1 and red 2 READINGS are blocked as well as the deletion routing; routing HELD; fix the harness or the floors before anything else | not applicable |
| 9. the OD-1 per-turnover trace | none: report-only | a planted trajectory and journal with known per-turnover counts is reproduced exactly; the same trace on an engine with no slot is the control (3.4) | reported only; a dated decision row that reads it decides whether (c) is owed; the trace triggers nothing | not applicable |

## 11. Freezing conditions (this file is UNFROZEN)

Not frozen until: (1) a 3-lens review panel has read this r4 and CONFIRMED it (the r3 panels asked for the fixes folded here; this fold is unreviewed), with PANEL CONFLICT PC-1, PC-2 and PC-3 DEBATED and RULED, the five VERDICT departures of A.3 reviewed, OD-12's axis (8.1) and OD-5's reading of line 187 (9.2) named for it;
(2) OD-1 has a decision row. CORRECTION 9 (OD verdict): this condition is met by the OD-1 decision row ONLY WHEN THE ORCHESTRATOR WRITES IT. The OD verdict file is not that row, and neither is this file;
(3) OD-3 to OD-5, OD-8 and OD-10 are filled: their rulings are above AND every open input of the count formula stands in the frozen text (OPEN-3 to OPEN-9: the interval level, the SD_upper method, normal or t, the assurance method, the pilot's seed count, the three block bases and sizes and q, the cap) (all three panels, reading (i)); the count itself comes by a dated pre-data amendment after the pilot, which carries a freeze marker the gate reads. Or the existence-only scope of 9.1 is accepted in writing;
(4) OD-6 and OD-14 have a named parameter source (done in 4.0) and OD-12 names its axis AND unit (8.1; OPEN-12, per PC-1);
(5) a reviewer has re-read the int3 source lines still carried (section 13); this lane's re-reads are listed in the header;
(6) OD-9 and OD-11 have a recorded choice. Decision rows are the orchestrator's: the OD-11 row records the turnover form as a reading with (c) owed later AND the two departures of 3.3a item 6; a further row records the per-refit reading of P4d 576 (2.1; method 11) and the interim conflict with P4d 618 (7.1; method 12); OD-13's owner question is answered or recorded as open with the pause unbuilt for this family;
(7) OPEN-1 and OPEN-2 (slot positions), OPEN-11 (boundary origin), OPEN-13 (exempt set for the density red), OPEN-15 (red hydration), OPEN-10 (r* for the two searches, filled before any existence-block data) and OPEN-17 (seeds of the re-run) are filled;
(8) the P3 exemption row of 7.3 exists with a date, an expiry and a retirement trigger (OPEN-14), and the exemption-ceiling question of 7.3 is read.
The pause (verdict step 6) and the standing-problem opening rule wait on this freeze. Build order steps 3 and 4 (admission slot, encoder in birth rows) are not gated by any OD, but step 3's reds need OPEN-1 and OPEN-2 registered first.


## 12. Build order (the OD verdict's section 5, RESTORED; throwaway homes only; one change per commit; red first; nothing here is a landing or a push)

r3's section 12 did not carry the OD verdict's order (stats B1): it put the pilot before the predicate, merged the predicate half and the budget half into one step, and dropped the re-run rule. Restored here to the verdict's lines 399-434 (re-read), with the panel additions marked.
1. Document, lane gap4-prereg: this r4. Then the 3-lens panel CONFIRM on r4 and the debate on PC-1 and PC-2 (r5 adds PC-3 and a confirm pass on r5).
2. Orchestrator acts, not builder acts: the OD-1 decision row (k_max exemption, quoting its authority); the OD-11 decision row (turnover form as a reading, (c) owed later, the two departures of 3.3a item 6); the decision row for the per-refit reading of P4d 576 (method 11); the item for the interim conflict with P4d 618 (method 12); the P3 exemption row (OPEN-14); the owner question of OD-13 held ready. No commit by the builder.
3. [verdict 2] growth/neurogenesis_engine.py: the admission slot, with OPEN-1 and OPEN-2 registered first. Red: a never-grown engine with a refusing slot grows nothing, trace per ask (red 4); red 8 for the post-fit restore. Control: the no-slot byte-identity tests. Not gated by any OD.
4. [verdict 3] growth/growth_loop.py: birth rows take the caller's encoder. Not gated by any OD.
5. [verdict 4] growth/growth_loop.py: the standing family's own opening rule, with the OD-1 exemption and the OD-11 opening row that carries the allowance, the opening transition count and (per OPEN-11) the boundary origin. Reds first: a fourth episode draws a budget while a taught problem is still refused at k_max; a fresh process folds the same allowance and spend and the chosen boundary property (red 5b). Needs step 2's rows.
6. [verdict 5] growth/grower.py: the admission body. Red added by OD-2: a non-test call with a density and no named record is refused ("non-test" defined by OPEN-13). Tests use the labelled fixture only.
7. Instrument control, no source change, needs only the stream: OD-6's planted and structure-free pair with the cycle-length guard, predicate not in the loop. Also the flip-count instrument with its planted-trace red, no printed mean and no per-seed value, and the two NEW per-refit records with their planted red. These are benchmark harness (P3) and need no charge (7.3).
8. [verdict 6, first half] The predicate half of the pause, after r4 is frozen. Content: predicate with tick matching and OD-9 (b), the pre-fit ask, the measurement-only branch. Reds in this order (all one-shot existence checks, none needs the pilot): the measurement-row control; red 2 (existence only, VC-1); red 1 with a retained model; the OD-9 restored-engine red and the planted no-match row; the weld-shut red on OD-14's concatenation with its mutant; red 5d at the writers.
9. Runs on the GATED engine of step 8, throwaway home, no source change (stats B1 a, b): the registered pilot (OD-3) on both conditions; the dated pre-data amendment that fills OD-8's count; the main flip-rate report with its two cost columns (OD-7).
10. [verdict 6, second half] The budget half, kept APART from step 8 so that a budget null "stops this step there" without stopping the predicate half (stats B1 d): post-fit refusal and turnover renewal by OD-11's counting rule. Reds in this order: the planted-allowance refusal control; red 5a; the constructed budget red on a post-first episode, aimed at cumulative binding (8.2). A budget null follows OD-12, OD-13 and 8.4 and stops this step there. After it: OD-1's per-turnover trace (it needs renewal; report-only). RULE RESTORED (OD verdict 427-428; stats B1 c): if the budget half changes the gated engine's behaviour on the registered seeds, the flip-rate report is re-run on FRESH registered seeds (their registration is OPEN-17) and both are kept; without this the main-report seeds could be re-read after a code change, an unregistered second look (POLICIES 189-190).
11. [verdict 7] Restore: the verdict's members plus OD-9 (d), the floors tick as an optional member, as its own commit with its three reds.
12. [verdict 8] On every head from step 3 on: tests/test_grower.py::test_brain_five_arm_matches_t0, ruff check and format.
Waits on an owner act or another lane and is not in this order: plan step T2, the ARB landing, the C7 writer-set choice, Part B's run and record (OD-2), any beta or margin, the owner's answer on the pause (OD-13), any live-lake write, landing or push.

## 13. Not verified by this document

The plan MERGE-PLAN-research-1016-DESIGN.md (absent at its named path per the verdict; every statement about T2 to T6, O-B and D-1 is as quoted in the design); GrowthStop._decide and _WINDOW; whether the structure-free condition ever adopts a unit; candidate_lifecycle; _write itself (167-175, read only by the code panel) and the ledger row kinds beyond the fold; where and when the growth blob is saved and whether its bytes are pinned; growth_loop.py:435 and the fingerprint seeds (carried); unit_label_gate.py; the GAP4 lane worktree, its test files and tests/test_standing_problem_pause.py (not named to this lane; code table A46 UNREADABLE); a Part B record outside int3; the live brain's refit cadence; neurogenesis_engine.py 612-614 and 452, ng_snn.py 195-217 and the J2 line numbers 392, 414, 528, 548-549, 573-586 (carried from the panels); POLICIES 187-196, 291-293, 280-281 (carried); the first verdict's O6 item 3 wording (DEBATE-GAP4-O1O7-VERDICT-fable.md:249, carried); every reading predicted for any stream (all need runs); the int3 head sha; D-680's text; marginal_holdout's body; reconcile_batches and taught_problems.budget; the exemption-ceiling logic of dormancy_gate (7.3); the lines after 772 of neurogenesis_engine.py (769-770, where the model is adopted, were read in r5); whether a live experiment depends on default growth on its home (campaign folders were not opened, by rule). The post-fit ask positions (OPEN-2) rest on this lane's reading of 725-772 only.

## 14. Change log, r3 to r4

| item | what changed in r4 |
|---|---|
| header, A | STATUS and sources; A.1 rules; A.2 PANEL CONFLICT PC-1 and PC-2; A.3 five departures from the OD verdict (VC-1 to VC-5); A.4 sixteen OPEN fields |
| 0 | OD-1, OD-12, OD-13 table cells updated |
| 0.1 | NULL-RECORD is the gate's line verbatim; extras on following lines; HYPOTHESIS tag lifted; mde is 1.6 / M, 3 / M is the upper bound |
| 1.1, 1.2 | max() nuance on restore; SOLVED writers are record_attempt and set_state, 206-207 is the fold |
| 1.3 | slot positions OPEN-1 and OPEN-2; the early-return claim corrected; post-fit state restore; two consults |
| 1.4, 5 | units added and units pruned are NEW records, not existing columns |
| 1.5 | red asserted at the first refit that passes 641 and 651; hydration OPEN-15 |
| 2.1 | departure from P4d 576 routed to a decision row; one HYPOTHESIS tag lifted, one carried |
| 3.2, 3.9 | beta claim corrected (field has no default; 932 and 1233); _write read at code level |
| 3.3, 3.3a | first-episode vacuity restricted; counting conditions 1 to 7; two departures to name in the OD-11 row |
| 3.4 | 180 corrected; trace trigger struck; verdict's words and control restored |
| 3.5a | cumulative binding, failing case at 700 inherited units |
| 4 | red 2 existence only (VC-1); red 4 trace per ask; 5b, 5c, 5d reworded; red 8 and the wrong-direction control added |
| 5 | forbidden words widened; own target per condition |
| 6.1, 6.4 | 733 re-read; the 2.7e4 value also appears in src at main(); exempt set OPEN-13 |
| 7.1, 7.3 | interim conflict routed; P3 exemption row fields, ceiling read by keyword only |
| 8 | rewritten: 8.1 axis with PC-1, cumulative 8.2, 8.3 with 982, new 8.4 power for the two searches, new 8.5 dormancy and landing |
| 9 | pilot engine, printed output, formula, cap, degenerate rule, missed-target label, existence block rule, fresh-seed rule, gate note corrected; the stats panel's disclosure corrected in direction |
| 10 | INCONCLUSIVE column; rows 8 and 9 added; row 7 gains a positive control |
| 11 | freeze conditions widened (PC rulings, OPEN fields, P3 row, decision rows) |
| 12 | OD verdict order restored; budget half apart from predicate half; re-run rule |
| 13 | not-verified list updated |
| 15 | new: finding-by-finding table |


## 15. Answer table: panel, finding id, how answered (section), or NOT ANSWERED and why

Status of every answer: DRAFT, UNFROZEN, panel confirm owed. OPEN means a named field in A.4 that this lane left open on purpose.

| panel | finding id | how answered (section) |
|---|---|---|
| stats | B1 (a to d) | ANSWERED: order restored, pilot engine named, re-run rule restored, halves split (9.2, 12 steps 8 to 10, A.3 VC-5) |
| stats | B2 | ANSWERED: trace trigger and changed control struck, verdict words restored (3.4, A.3 VC-3) |
| stats | B3 | ANSWERED with a correction: printed list registered, nothing per seed (9.2); the panel's mean-leak disclosure is corrected in direction by this lane and flagged for confirm |
| stats | B4 | ANSWERED in structure: formula registered, degenerate rule pre-data (9.2, VC-2); the values (level, SD_upper method, z or t, assurance method, cap) are OPEN-3 to OPEN-6 and OPEN-9, because no file gives them |
| stats | B5 | ANSWERED: INCONCLUSIVE label, no seeds added (9.2) |
| stats | B6 (a to d) | ANSWERED in structure: mde 1.6 / M_eff, null-or-INCONCLUSIVE rule, scale check (8.4, 0.1); r* and the minimum M_eff are OPEN-10 |
| stats | C1 (a) | PARTLY: M_eff as seeds times turnovers is the stats and method definition; the code panel counts refits (predicate) and eligible chances (budget); PANEL CONFLICT PC-1, OPEN-12 |
| stats | C1 (b), (c), (d) | ANSWERED (8.1: agreed list) |
| stats | C2 | ANSWERED: conditions listed and carried as freeze condition (3) (9.2, 11) |
| stats | C3 | ANSWERED: B5 label, fresh-seed rule (9.1, 9.2) |
| stats | C4 (a), (c), (d), (e) | ANSWERED (3.3a items 3, 2, 5, 3 and 6a; 3.3) |
| stats | C4 (b) | PANEL CONFLICT PC-2 with the method panel; OPEN-11 (3.3a item 7) |
| stats | C5 | ANSWERED: red 2 existence only (4, 9.1, A.3 VC-1) |
| stats | C6 | ANSWERED: rule for qualifying seeds, all seeds run and reported; q and block size OPEN-8 (9.1) |
| stats | C7 | ANSWERED (5, 9.1) |
| stats | C8 | ANSWERED: INCONCLUSIVE column (10) |
| stats | C9 | ANSWERED (8.5) |
| stats | C10 | ANSWERED: tag lifted, POLICIES 954-956 re-read by this lane (0.1) |
| method | 1 | ANSWERED: gate line verbatim (0.1) |
| method | 2 | ANSWERED in the label (axis=ticks recorded, 8.1); unit of count is PC-1 |
| method | 3 | ANSWERED in structure (8.4); r* is OPEN-10 |
| method | 4 | ANSWERED (8.5) |
| method | 5 | ANSWERED: both grounds, NULL-RECORD for the pause (8.3, A.3 VC-4) |
| method | 6 | ANSWERED (4, A.3 VC-1) |
| method | 7 | NO CHANGE ASKED (AGREE); red 5d site now re-read at growth_loop.py:259-264 (4) |
| method | 8 | ANSWERED (4, red 4 and 5c) |
| method | 9 | ANSWERED: trigger struck, method's second option named in A.3 (3.4) |
| method | 10 (a), (b) | ANSWERED (10 rows 7 and 8, 4) |
| method | 11 | ANSWERED: routed to a decision row (2.1, 11, 12 step 2) |
| method | 12 | ANSWERED: routed (7.1, 11, 12 step 2) |
| method | 13 (a) to (d) | PARTLY: (a), (c), (d) answered (8.1); (b), the unit, is PC-1 |
| method | 14 | ANSWERED in structure (9.2, 11); the four inputs are OPEN-3, OPEN-6, OPEN-7, OPEN-8 |
| method | 15 (a) to (c) | ANSWERED (9.2, 9.1, 3.4) |
| method | 16 (a) | PANEL CONFLICT PC-2; OPEN-11 (3.3a item 7, red 5b) |
| method | 16 (b) | ANSWERED (3.3a item 6b) |
| method | 17 | ANSWERED in structure: what is exempt and the row fields (7.3); date, expiry and trigger date are OPEN-14, the orchestrator writes the row |
| method | 18 | PARTLY: read by keyword only (region_charge_floor.json floor 8; dormancy_gate EXEMPT at line 130). NOT ANSWERED whether a ceiling is touched: the ceiling logic was not read; stays HYPOTHESIS (7.3, 11 item 8) |
| method | 19 | ANSWERED (7.3, 12 step 7) |
| code | F1 | ANSWERED: corrected, positions OPEN-1 and OPEN-2, trace per ask (1.3, 4 red 4) |
| code | F2 | ANSWERED (1.4, 5, 9.2 instrument line) |
| code | F3 (CHALLENGE) | ANSWERED: cumulative binding, failing case re-done by hand, split-off struck, red 7 re-aimed, vacuity restricted (3.5a, 3.3, 8.1, 8.2) |
| code | F4 | ANSWERED: restore rule and red 8 (1.3, 4) |
| code | F5 | ANSWERED; hydration is OPEN-15 (1.5) |
| code | F6 | ANSWERED (1.2, 4 red 5d) |
| code | F7 | ANSWERED (3.2, 3.9) |
| code | F8 | ANSWERED in structure (6.4); the exempt set is OPEN-13 |
| code | F9 | ANSWERED (8.3, A.3 VC-4) |
| code | F10 | ANSWERED (3.4) |
| code | F11 | ANSWERED (9 gate note) |
| code | F12 | PARTLY: 733 re-read and lifted; l_max None on the default brain re-read (394, brain.py 1570-1578) and stated in 8.1; 612-614 and the 9000-9999 seed block remain CARRIED, not re-read (2.1, 9.2); GrownUnit window field not re-read, 3.8 unchanged |
| code | F13 | ANSWERED in structure (1.3 two consults); the order is part of OPEN-1 |
| code | ruling (i) | ANSWERED (9.2, 11) |
| code | ruling (ii) | ANSWERED (9.2, 9.1 fresh-seed rule) |
| code | ruling (iii) items 1 to 4 | ANSWERED (3.3a, 3.5a) |
| code | section D (predicate) | CONFIRM kept (8.1); unit is PC-1 |
| code | section D (budget; buffer_cap sentence; eligible chances) | PANEL CONFLICT PC-1 (A.2, 8.1); r3's buffer_cap sentence withdrawn as settled, ng_snn.py:152 re-read |
| code | A7, A9, A13, A31, A36, A38, A40 | ANSWERED (1.1, 1.5, 2.1, 3.2, 3.9, 6.1, 6.4) |
| code | A46 (lane worktree and test file) | NOT ANSWERED: not named to this lane; stays UNREAD (13) |


## 16. Change log, r4 to r5 (condition id, line before, line after)

Scope: ONLY the conditions of PANEL-CONFIRM-GAP4-r4-stats-opus.md (N1 to N4, and its PC-1 and PC-2 positions), PANEL-CONFIRM-GAP4-r4-method-opus.md (N1 to N4, C3, C4, and section D) and PANEL-CONFIRM-GAP4-r4-code-opus.md (C1 to C5, and section D). Every other line is r4 byte for byte, including section 15 (the r4 answer table, not re-issued) and section 14 (the r3 to r4 log). Line numbers are r4's. Nothing was run in this lane: no python, pytest, git, shell or REPL arithmetic; the one source read was neurogenesis_engine.py:760-772 in the int3 worktree (read only). Hand-computed figures are tagged in place.
Condition-to-entry map: stats N1, method N1 and code C1 are ONE defect, folded as PANEL CONFLICT PC-3 (not picked, per the instruction); stats N2 is stats-N2; stats N3 is OPEN-17 and the step 10 edit; stats N4 is stats-N4a and stats-N4b; method N2, N3, N4 are method-N2, method-N3, method-N4 and method-N4b; method C3 (ceiling read) was already freeze condition 8 and is listed in section 17; method C4 is OPEN-10-row; code C2 is code-C2-and-PC3-219a; code C3 is code-C3; code C4 is code-C4-1.3, code-C4-red8, code-C4-s13a, code-C4-s13b and OPEN-2-row; code C5 is code-C5; the PC-1 and PC-2 positions of all three panels are PC-1-confirm and PC-2-confirm-and-PC-3, and OPEN-11-row.
Not folded and why: stats C1 to C10 and B1 to B6, method findings 1 to 19 (except 18 and N-items), code F1 to F13 are CLOSED in the confirm files and need no change. Method finding 18 stays open (section 17). Code section D items that are PC-1 points stay open.

- HDR-title (r5 naming; r4 line 1)
  - before: # PREREG-GAP4-STANDING-PROBLEM.r4 -- pre-registration of the percept standing problem
  - after: # PREREG-GAP4-STANDING-PROBLEM.r5 -- pre-registration of the percept standing problem
- HDR-status (r5 naming and status; r4 line 3)
  - before: STATUS: DRAFT. UNFROZEN. 3-lens panel CONFIRM OWED on this r4 (the three panels that read r3 asked for fixes; this r4 is the fold, and the fold is itself unreviewed).
  - after: STATUS: DRAFT. UNFROZEN. This is r5: r4 with ONLY the conditions of the three r4 confirm files folded (PANEL-CONFIRM-GAP4-r4-stats-opus.md, PANEL-CONFIRM-GAP4-r4-method-opus.md, PANEL-CONFIRM-GAP4-r4-code-opus.md, same folder); every other line is r4 byte for byte, and the r4 header lines below are r4's own history. Where a condition exposed two rules for one thing, nothing was picked: it is a named PANEL CONFLICT (PC-3 is new; PC-1 and PC-2 are kept and gained the confirm-pass positions). The change log is section 16 (condition id, line before, line after); every item still open before a freeze is section 17. The r5 fold is itself unreviewed; a confirm pass on r5 is owed. (r4 status, kept:  [...cut for the log; full text at the named place]
- PC-1-confirm (stats PC-1 position; method D PC-1; code section D note; r4 line 27)
  - before: The axis and unit of the 10x are OPEN-12 until the debate rules.
  - after: same line plus, appended: - CONFIRM-PASS POSITIONS added in r5 (information for the debate; nothing is picked). Stats (r4 confirm): the M in the mde (1.6 / M) must count effectively independent chances, whatever label RETEST-RECORD carries. Refits are acceptable as the predicate's AXIS but NOT as that M: at harness cadence 3 refits fall in a 60-row turnover and consecutive refits share 980 of 1000 rows, so counting refits makes M about 3 time [...cut for the log; full text at the named place]
- PC-2-confirm-and-PC-3 (stats PC-2 withdrawal; method D PC-2; NEW PC-3 from stats N1, method N1, code C1; r4 line 33)
  - before: the boundary origin is named in the frozen text, and the choice is OPEN-11.
  - after: same line plus, appended: - CONFIRM-PASS POSITIONS added in r5 (nothing is picked). Stats (r4 confirm): WITHDRAWS the re-phase alternative of its C4 (b) and takes the method panel's position, a persisted running buffered-transition count so a restarted engine opens its next episode at the same transition as an uninterrupted one (OPEN-11 option a). Reason: if boundaries re-phase at each restart, the grid, and so the chance count M and each epi [...cut for the log; full text at the named place]
- OPEN-2-row (code C4; r4 line 48)
  - before: (a) after the prune and survivor re-index (746) and before the scoring and trajectory append (747-752), refusal scoring the retained model as 667-682 does; (b) after 752
  - after: (a) after the prune and survivor re-index (746) and before the scoring and trajectory append (747-752), refusal scoring the retained model as 667-682 does AND returning before the model adoption at neurogenesis_engine.py:769-770 (code C4); (b) after 752
- OPEN-10-row (method C4; r4 line 56)
  - before: Also the smallest M_eff that makes a first search a powered null |
  - after: Also the smallest M_eff that makes a first search a powered null. TIMING (method C4): filled BEFORE any existence-block data; a value chosen after any existence-block data voids 8.4 |
- OPEN-11-row (method D PC-2; r4 line 57)
  - before: (b) disclose that boundaries re-phase at each restart and say how the open episode is closed. Per PC-2 |
  - after: (b) disclose that boundaries re-phase at each restart and say how the open episode is closed (method confirm: acceptable on throwaway homes for steps 5 to 10 only if option (a) is required before T2). Per PC-2 |
- OPEN-17-row (stats N3; r4 line 62)
  - before: | OPEN-16 | 6.4 | which Part B table entry is read, pooled or a band | carried from r3: the decision row names it |
  - after: same line plus, appended: | OPEN-17 | 9.2, 12 step 10 | the seeds of the flip-rate re-run after the budget half changes the gated engine (stats N3): r4 says "FRESH registered seeds" but registers only three blocks | (a) register a fourth contingency block now (base and size added to OPEN-8); (b) name the re-run's seeds by a dated pre-data amendment before it runs, disjoint from all three registered blocks |
- code-C3 (code C3; r4 line 137)
  - before: Changing only the fold would still write a SOLVED row into the immortal store and only read it differently (code F6).
  - after: Changing only the fold would still write a SOLVED row into the store and only read it differently (code F6; that the store is IMMORTAL for problem rows is HYPOTHESIS: growth_loop.py:278 establishes immortality for UNIT birth rows, carried from the code panel, code C3).
- code-C4-1.3 (code C4; r4 line 152)
  - before: (HYPOTHESIS: adoption of the model, self._model, happens after line 760, which this lane did not read).
  - after: (adoption of the model is self._model = model at neurogenesis_engine.py:769 and self._batch_beta at 770, read by this lane in r5, int3 worktree read only, so under option (a) a refusal placed between 746 and 747 must return BEFORE 769 and 770, or the refused model is adopted anyway; code C4).
- code-C4-red8 (code C4; r4 line 338)
  - before: self._pruned is restored; for a never-grown engine _placement is empty.
  - after: self._pruned is restored, and self._model is still the retained model (the refused model was not adopted at 769-770; code C4); for a never-grown engine _placement is empty.
- code-C4-s13a (code C4 (consistency); r4 line 548)
  - before: the lines after 760 of neurogenesis_engine.py (where the model is adopted);
  - after: the lines after 772 of neurogenesis_engine.py (769-770, where the model is adopted, were read in r5);
- code-C4-s13b (code C4 (consistency); r4 line 548)
  - before: rest on this lane's reading of 725-760 only.
  - after: rest on this lane's reading of 725-772 only.
- code-C5 (code C5; r4 line 249)
  - before: needs held-out gains that keep arriving past 60 added units. Whether that happens is HYPOTHESIS and needs a run (section 8).
  - after: same line plus, appended: This is the per-batch route only; binding is on CUMULATIVE episode spend (3.5a), so a reader of this sentence alone must not take it as the whole.
- code-C2-and-PC3-219a (code C2; stats N1, method N1, code C1 (PC-3); r4 line 219)
  - before: The first episode's allowance (every buffered transition) cannot bind BY ARITHMETIC ONLY IF the episode is a single refit, because
  - after: The first episode's allowance is a PANEL CONFLICT (PC-3): every buffered transition (this paragraph and 3.4) or refit_holdout(n) at the opening refit's n (3.3a item 3); neither is picked here. IF the allowance is every buffered transition, it cannot bind BY ARITHMETIC IF the episode is a single refit (a sufficient condition only; a multi-refit first episode is not excluded, code C2), because
- PC3-219b (code C1 (PC-3); r4 line 219)
  - before: and a first episode spans about three refits at the harness cadence, so up to
  - after: and a first episode spans about three refits at the harness cadence ONLY AT A FULL BUFFER (below n = 180, refit_holdout(n) = n // 3, and while n is under 60 each refit's 20 new rows pass the boundary, so the episode is one refit; code C1, hand-reasoned; 60 // 3 = 20 re-checked by hand by this lane), so up to
- PC3-219c (stats N1, method N1, code C1 (PC-3); r4 line 219)
  - before: The vacuity claim is therefore RESTRICTED to a first episode that is one refit, or must be argued cumulatively; it is DISCLOSED as such (P8 item 4).
  - after: same line plus, appended: It holds only under the every-buffered-transition rule; under the refit_holdout rule a full-buffer first episode is an ordinary 60-unit episode, is not vacuous and can bind (PC-3).
- PC3-224 (PC-3; r4 line 224)
  - before: it is written into the opening row (3.9).
  - after: same line plus, appended: This conflicts with the first-episode allowance of 3.3 and 3.4 (PC-3, not picked).
- PC3-232 (code C1, F10 premise (PC-3); r4 line 232)
  - before: and under 3.3 the first episode's allowance is every buffered transition, not 60; so k_max would end default growth after the first episode plus two 60-row turnovers, that is the fill plus 120 new transitions at a full buffer (hand-computed, code panel), not after 180.
  - after: and under 3.3, IF the first episode's allowance is every buffered transition, not 60 (PC-3, not picked), k_max would end default growth after the first episode plus two 60-row turnovers, that is the fill plus 120 new transitions at a full buffer (hand-computed, code panel), not after 180; the code panel reads this figure as resting on that rule, so it is HELD with PC-3.
- PC3-325 (method N1, stats N1 (PC-3); r4 line 325)
  - before: For the BUDGET it covers nothing: the first episode's allowance is vacuous when the episode is one refit (3.3), and that disclosure
  - after: For the BUDGET it covers nothing ONLY under the every-buffered-transition rule of PC-3 (the first episode's allowance is then vacuous when the episode is one refit, 3.3); under the refit_holdout rule the first batch has a budget component that would need its own red (method N1); that disclosure
- PC3-330 (method N1 (PC-3); r4 line 330)
  - before: the budget part is vacuous for it and is not claimed.
  - after: the budget part is vacuous for it and is not claimed (under the every-buffered-transition rule only; PC-3).
- PC3-425 (method N1 (PC-3); r4 line 425)
  - before: STRUCTURAL CASES split off first (case i): the first episode when it is a single refit (3.3).
  - after: STRUCTURAL CASES split off first (case i): the first episode when it is a single refit (3.3), ONLY under the every-buffered-transition rule; HELD with PC-3.
- PC3-456 (stats N1 (PC-3); r4 line 456)
  - before: the first episode is excluded and only turnovers that read unsolved count.
  - after: the first episode is excluded (which episode is "post-first" depends on PC-3, stats N1) and only turnovers that read unsolved count.
- stats-N2 (stats N2; r4 line 487)
  - before: count = the smallest whole number at or above (q times SD_upper / w) squared, where w = 1/6 (OD-4), q is the quantile of OPEN-5 at the level of OPEN-3,
  - after: count = the smallest whole number at or above (z_q times SD_upper / w) squared, where w = 1/6 (OD-4), z_q is the quantile of OPEN-5 at the level of OPEN-3 (renamed from q in r5, because q is also the number of qualifying peak = 1.0 seeds in 9.1 and OPEN-8; stats N2),
- stats-N3 (stats N3; r4 line 541)
  - before: the flip-rate report is re-run on FRESH registered seeds and both are kept;
  - after: the flip-rate report is re-run on FRESH registered seeds (their registration is OPEN-17) and both are kept;
- freeze-7 (stats N3, method C4, method C3 kept; r4 line 524)
  - before: OPEN-15 (red hydration) and OPEN-10 (r* for the two searches) are filled;
  - after: OPEN-15 (red hydration), OPEN-10 (r* for the two searches, filled before any existence-block data) and OPEN-17 (seeds of the re-run) are filled;
- freeze-1 (PC-3 added; r4 line 518)
  - before: with PANEL CONFLICT PC-1 and PC-2 DEBATED and RULED,
  - after: with PANEL CONFLICT PC-1, PC-2 and PC-3 DEBATED and RULED,
- step1 (PC-3 added; r4 line 532)
  - before: Then the 3-lens panel CONFIRM on r4 and the debate on PC-1 and PC-2.
  - after: Then the 3-lens panel CONFIRM on r4 and the debate on PC-1 and PC-2 (r5 adds PC-3 and a confirm pass on r5).
- stats-N4a (stats N4; r4 line 508)
  - before: that is a null on the stream routed by section 8 and the reading is HELD, not a broken branch |
  - after: that is a null on the stream routed by section 8 and the reading is HELD, not a broken branch. That stream null IS the predicate-reachability search of 8.4 (the SOLVED reading is not reachable on the structured condition) and uses that search's r* and M_eff; without this tie it would have no power rule and would be INCONCLUSIVE by default (stats N4) |
- stats-N4b (stats N4; r4 line 508)
  - before: a stream null that is under-powered (8.4): INCONCLUSIVE, HELD
  - after: a stream null that is under-powered by the predicate-reachability search's r* and M_eff (8.4): INCONCLUSIVE, HELD
- method-N2 (method N2; r4 line 460)
  - before: The 10x re-test's attempt set is therefore pre-registered NOW (its axis and unit are OPEN-12), so that a budget null does not red every battery after the next push while a re-test is designed. This is not needed for the freeze; it is named so landing cannot miss it.
  - after: The 10x re-test's attempt set is therefore to be pre-registered once OPEN-12 is ruled, before any budget-half run (step 10), so that a budget null does not red every battery after the next push while a re-test is designed. An attempt set whose axis and unit are open is not pre-registered, so r4's word "NOW" is withdrawn (method N2). The attempt set is not needed for the freeze; it is named so landing cannot miss it.
- method-N3 (method N3; r4 line 395)
  - before: and now ROUTED (method finding 12): it is an item of the orchestrator's step-2 list (section 12) and of the owner-question list beside OD-13, so it has an owner and a date.
  - after: and now ROUTED (method finding 12): it is an item of the orchestrator's step-2 list (section 12) and of freeze condition 6 (section 11), so it has an owner and a date. (r4 also said it was on the owner-question list beside OD-13; 8.3's owner question names only the pause, so that clause is dropped in r5, method N3. The other fix, adding the 618 conflict to 8.3's owner question, was not taken; it is listed in section 17 for the orchestrator.)
- method-N4 (method N4; r4 line 107)
  - before: the candidate counts M (refits with a retained model; seeds times post-fill turnovers; eligible chances where defined; per PC-1, OPEN-12)
  - after: the candidate counts M as COVARIATES (refits with a retained model; seeds times post-fill turnovers; eligible chances where defined; per PC-1, OPEN-12), while the record's single mde= field is computed from the M_eff that the PC-1 ruling defines and from no other count, so it cannot be chosen after data from whichever count gives the smaller figure (method N4)
- method-N4b (method N4; r4 line 455)
  - before: Until PC-1 is ruled, the candidate counts are recorded side by side (0.1).
  - after: Until PC-1 is ruled, the candidate counts are recorded side by side (0.1) as covariates, and the mde= field is not written from any one of them.


## 17. Items still open before a freeze (r5)

Status of everything below: DRAFT, UNFROZEN. Nothing here is decided by this file. A fact not read in a file is tagged HYPOTHESIS elsewhere in the document.

### 17.1 PANEL CONFLICTS (each needs a debate and a ruling; freeze condition 1)
| id | what is in dispute | where | note |
|---|---|---|---|
| PC-1 | the unit in which chances are counted (refits; seeds times post-fill turnovers; eligible chances), whether buffer_cap may be the budget's axis, and the label recorded | A.2, 8.1, 8.2, 8.3, 0.1, 10 | confirm-pass positions of all three panels are in A.2; the method panel conceded point (c)'s code fact; the debate brief should quote 8.1's ng_snn.py:152 fact |
| PC-2 | whether episode boundaries may re-phase at restart, and when a persisted count is required | A.2, 3.3a item 7, 3.9, red 5b | the stats panel withdrew its re-phase alternative; the method panel offers re-phase on throwaway homes with a persisted count required before T2 |
| PC-3 (new) | the first episode's allowance: every buffered transition (Rule A) or refit_holdout(n) at the opening refit's n (Rule B), and so which episode is post-first | A.2, 3.3, 3.3a item 3, 3.4, 4 red 4 and 5c, 8.1, 8.4 | the ruling must state which refit opens the first episode, its allowance, when it ends, and whether the problem opens on a hydrated engine; the code panel allows routing it to the OD-11 decision row |

Also owed before freeze (reviews, not conflicts): the five A.3 departures VC-1 to VC-5 reviewed; OD-12's axis and OD-5's reading of line 187 named for the panel; a confirm pass on this r5 fold.

### 17.2 OPEN fields (A.4; none is filled; all are named inputs, no value is chosen in this file)
| id | what is needed | freeze condition |
|---|---|---|
| OPEN-1 | position of the pre-fit ask | 7 |
| OPEN-2 | position of the post-fit ask; option (a) must return before the adoption at 769-770 | 7 |
| OPEN-3 | interval level behind the half-width target | 3 |
| OPEN-4 | method and level of SD_upper | 3 |
| OPEN-5 | normal or t quantile (the quantile symbol is z_q in r5) | 3 |
| OPEN-6 | how assurance .8 is carried | 3 |
| OPEN-7 | the pilot's seed count (disclosed session call) | 3 |
| OPEN-8 | the three block bases and sizes; q, qualifying peak = 1.0 seeds | 3 |
| OPEN-9 | cap on the main count (computed before data from the 0.5 ceiling) | 3 |
| OPEN-10 | r* for the two searches, filled before any existence-block data; smallest M_eff for a powered null | 7 |
| OPEN-11 | boundary origin and what a restart does (per PC-2) | 7 |
| OPEN-12 | unit and axis of the 10x re-test (per PC-1) | 4 |
| OPEN-13 | exempt set for the non-test density red | 7 |
| OPEN-14 | the P3 exemption row: date, expiry, retirement trigger (the orchestrator writes it) | 8 |
| OPEN-15 | whether the OD-9 restored-engine red hydrates the buffer | 7 |
| OPEN-16 | which Part B table entry is read, pooled or a band | decision row |
| OPEN-17 (new) | seeds of the flip-rate re-run after the budget half: a fourth block now, or a dated pre-data amendment | 7 |

### 17.3 Owner questions
1. OD-13: was the pause meant for posed problems only, or does it also bind the standing family? (8.3; stays an owner question; until answered the pause is UNBUILT for this family.)
2. Refusing default growth on the live home: an owner-typed option to be re-put when plan step T2 is designed (7.1).
3. If the orchestrator wants P4d 618's interim conflict on the owner list, add it to 8.3's question; r5 dropped the r4 clause instead (method N3). The orchestrator decides which fix stands.
4. D-680's exact scope (the owner's 2026-11-28 delegation) is HYPOTHESIS; the OD-1 decision row quotes it.

### 17.4 Orchestrator acts (decision rows; not builder acts)
OD-1 decision row (k_max exemption); OD-11 decision row (turnover form as a reading, (c) owed later, the two departures of 3.3a item 6, and, if PC-3 is routed there, the first-episode rule); the row for the per-refit reading of P4d 576; the item for the interim conflict with P4d 618; the P3 exemption row (OPEN-14); the OD-9 recorded choice. Reads owed: the exemption-ceiling logic of dormancy_gate (method finding 18, freeze condition 8; HYPOTHESIS whether a new EXEMPT row touches a ceiling); a reviewer's re-read of the int3 lines still carried (section 13, freeze condition 5).

### 17.5 Runs owed (none has been done; this lane ran nothing)
Build order steps 3 to 12 of section 12, in that order. In particular: the instrument control and the flip-count and per-refit-record instruments with their planted reds (step 7); the predicate-half reds and the existence block (step 8, block size OPEN-8); the registered pilot on both conditions, the dated pre-data amendment that fills the count, and the main flip-rate report (step 9); the budget-half reds, the written cumulative structural argument (checked BEFORE the first budget run), the constructed budget red on a post-first episode, and OD-1's per-turnover trace (step 10); the flip-rate re-run on fresh seeds if the budget half changes the gated engine (step 10, OPEN-17); the 10x re-test only after a POWERED null (8.1, 8.4); the restore commit and the byte-identity and five-arm checks on every head (steps 11 and 12). Attempt set of the 10x re-test to be written in full once OPEN-12 is ruled, before any budget-half run.
