# G9 / T117 -- the engine, end to end: campaign pre-registration (DRAFT pre-registration)

> **Status: DRAFT. Nothing in this file is frozen, and nothing has been run.**
> - Every number marked OWED below waits on a run (the pilot) or on an owner answer. No seed block is claimed.
> - Written statically by lane g9-prereg (Opus, docs only) on branch `claude/g9-prereg-1029`, parent `d8b3ef73`
>   (= `claude/g9-gaps-1029`). Policy and code anchors are read at `c4c10b28`; the arc's code equals that commit's
>   except `infra/_mathutils.rsa_drift` (added by `f0f50385`, test first in `fd987f3f`).
> - No test, brain, battery or gate was run (campaign rules 1-3, `lanes/engine-1024/LANE-RULES-CAMPAIGN-1029.md`).
> - It had no panel and no policy-enforcer read when written. **Fold 1 (2026-10-29, lane fold-g9)** folds the 2-lens panel
>   (lens A #6524, lens C #6528) and the launcher's ROUND 1b targets; the change list is the "Fold 1" section at the END,
>   the per-finding dispositions are `lanes/engine-1024/fold-g9-row/FOLD.md`. The policy lens has not read it yet.
> - **FOLD1 citations** read "FOLD1 finding n" (its findings list 1-11) or "FOLD1 owed n" (its owed list 1-8).
> - **Task:** T117 [G9] (`tasks.md:257`). The row's wording binds: this draft claims nothing T117 does not name.
> - **Anchors.** PLAN = `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`; TASKS = `specs/022-unified-brain-arc/tasks.md`;
>   POL = `docs/POLICIES.md` at `c4c10b28`; DI = `evidence/g9-campaign-design-input-DRAFT.md` at `d8b3ef73`
>   (its item 1-2 text `:19-86`, its g9-gaps addendum `:129-229`); FOLD1 = DI's "Panel fold 1" addendum, commit
>   `097944a5` on `claude/hw4-g9-1029` (board #6316). **FOLD1 is NOT an ancestor of this branch** (`git merge-base
>   --is-ancestor 097944a5 HEAD` = false), so its text was read with `git diff 7c1eebe2 097944a5 -- <DI>`; it is cited
>   as "FOLD1 finding n" (Fold 1 renamed; see below). Where FOLD1 and the g9-gaps addendum disagree, this draft follows FOLD1 and says so (section 5).

## 0. Raising-ambition record (self-apply, owner 2026-10-25)

- **Axis:** Depth. G9 is the engine's deciding campaign; the move is to make every arm, control and red one a careful
  experimentalist would accept, not to add questions.
- **Ladder.**
  - **R1:** gather PLAN's arms and G-R9's reds into one file with a P1 section that says "OWED".
  - **R2:** R1, plus the owner's four causal-organization arms mapped onto the arms that already serve them, the two
    missing arms (sleep-off, frozen floor) each with a non-method control and a red, endpoints read against the
    ENGINE's function with path-breaking controls, the drift items and the RSA red, and the full sequential design
    written down with every number either derived from a named source or marked OWED by the pilot that will measure it.
  - **R3:** freeze it: derive each seed count from a measured paired SD, run the boundary simulation, and edit the arm
    lists in PLAN:2036-2059 and TASKS:257.
- **PICKED:** R2.
- **The rung above, ruled out:** R3. POL:172-207 (P1 amendment item 1) requires the target to come from a measured SD,
  and none exists: the pilot needs the built G9 engine (G9 runs last, PLAN:2057) and campaign rule 1 forbids any run.
  The lane rules (`LANE-RULES-1029.md`, "Never touch ... any file your brief does not name") forbid editing PLAN and
  TASKS. POL:927 (P8 item 1) also bars claiming a red that has not been counted.
- **Outside judge:** the policy-enforcer's static read against POLICIES.md and the integrator's panel, each re-opening
  the file:line anchors. Later, mechanically: the P1 gate's field check (POL:203-207, when built), the boundary
  simulation (section 4.4) and the pilot. No statement here is a measurement.

## 1. What G9 is, and the engine sentence it serves

PLAN:2036-2059 and TASKS:257, condensed. In scratch brains (throwaway homes, never the live lake), on G2's problems
taught through G0's channel: the brain attempts; on failure G3's loop grows column-sized batches on the map and FEEDS
them into the reservoir; the brain transports weights (both forms as arms); G5's readout neurons answer and feed back
(the return path); the loop repeats until the solved predicate holds or the problem pauses at its budget; sleep prunes
and saves (G6); a FRESH PROCESS rebuilds the reservoir from lake records and re-solves with no regrowth and no teaching.

**Engine sentence (owner 2026-09-30, memory `feedback-evaluate-against-engine-function.md`):** fed-in neurons pass
through the reservoir to acquire relational properties that connect them to the existing brain. So the PRIMARY
endpoint is functional: a held-out relational readout, against controls that BREAK the path. Structural statistics
(in-degree, rates, drift) are secondary readings, never pass/fail bars unless tied to that endpoint.

G9 is also the owner's condition on transport ("as long as the engine can work", POL:595-600): transport lapses only
on its own measured failure, the whole engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing.

## 2. Arms

Every arm runs on the same seeds, the same problems and taught inputs, and the same probe set. Each mechanism is
credited only after it beats its simpler equal-capacity AND equal-compute arm (PLAN:1857). Each arm names its control:
one that is not the method (POL:930).

**Equal compute (Fold 1, lens A M2).** The loop stops at solve or at budget, so "the same number of ticks" cannot hold
under adaptive stopping. Rule: every arm is ALLOTTED one registered budget B (Brain ticks and teaching exchanges per
problem; B's value OWED, section 6 item 4). An arm whose validation predicate holds before B stops growing and teaching
(the engine's own rule) and idles, untaught, to B. E1 is read once per arm, at the end of B. Compute USED (ticks and
exchanges to solve) is reported per arm beside E1 as a descriptive reading, never a pass/fail bar.

**Splits (Fold 1, lens A M1).** Each registered problem's items are split, before any seed, into TRAIN (taught), VALIDATION
(the loop's solved predicate and its stop read only these) and TEST (E1 reads only these; the loop, the grower and the
readout's tuning never query them). The split rule and sizes are registered with the problems (section 6 item 4).

### 2.1 PLAN's arms (PLAN:2043-2053; TASKS:257)

| Id | Arm | What it isolates | Control (not the method) |
|---|---|---|---|
| A0c | the engine, copy-form transport only | -- | -- |
| A0a | the engine, activity-form transport only | -- | -- |
| A1 | reservoir removed (new neurons read directly) | the reservoir | A2 (the reservoir kept, the feed cut) so A1 is not the only cut of connection 2 |
| A2 | feed neutered: reservoir driven by norm-matched random units (G3's feed control) | the feed (connection 2) | norm matching: the random units' drive norm equals the fed units' |
| A3c | A0c with its transport neutered: a norm-matched random matrix | transport (copy) | norm matching |
| A3a | A0a with its transport neutered: the brain's drive time-shuffled (not norm-matched; TASKS:257's "norm-matched" fits the copy form only) | transport (activity) | the shuffle keeps the drive's marginal statistics |
| A4 | return path neutered | the return path | a time-shuffled return (T113's P6 test, TASKS:253) keeps its marginal statistics |
| A5 | growth OFF at the engine's final size (presized) | growth | SC-012b's equal-count silencing (`spec.md:202`): silencing grown units must drop the score; silencing an equal number of presized units must not |
| A6 | random growth, matched budget | targeted growth | budget matched in units, synapses and growth events |
| A7 | G7's T1 at engine level: column batches vs single neurons | the organizing unit | single-neuron growth at the same unit budget |
| A8 | G7's T4 task-score half: rule-grown wiring vs imposed columns vs random attachment | the wiring rule | imposed columns and random attachment at equal unit and synapse counts |

**Transport forms (Fold 1, lens A M3).** PLAN:2039 runs "both forms as arms" and PLAN:2055 keeps one, so the forms are
rivals: one engine per form (A0c, A0a), each against its OWN neuter twin (A3c vs A0c, A3a vs A0a). An engine carrying
both forms would let one form mask the other's neuter, and transport would lapse while it works. "A0" below means the
REFERENCE engine for every non-transport arm. Which form the non-transport arms (A1, A2, A4-A11, shams) carry is OWED to
the integrator (section 6 item 14): (alpha) the full arm set once per form (about 2x the cost); (beta) the copy form as
the registered reference (PLAN lists it first), A0a/A3a as the second form's pair only. Sizing below assumes (beta).

**P2 keep rule (written before data).** Per form x, the transport leg is the paired contrast A0x minus A3x (section 4.1).
- One form crosses its boundary and its engine passes the absolute gate (section 3.1): P2 keeps that form.
- Both cross: P2 keeps the form with the larger paired mean difference at the stop; if the two forms' paired E1 scores are
  equivalent (TOST at delta), the owner picks (no data-driven tie-break is invented here).
- Neither crosses: transport "changes nothing" ONLY if, for BOTH forms, A0x minus A3x is shown equivalent to 0 by TOST at
  delta (one-sided alpha .05 each side; stays .05: it decides the transport lapse, never a MET); then transport lapses
  (POL:599-600). A non-crossing that is not equivalent is
  INCONCLUSIVE for transport, never a lapse.

### 2.2 The owner's four causal-organization arms (mechanism evidence only)

Owner, 2026-10-13 (memory `project-snn-owner-consciousness-mechanism-tests-1013.md`, verbatim core): "Compare trained
and untrained populations at the same size. Compare targeted growth with random growth at matched budgets. Disrupt
specific feedback or information-sharing paths and test which abilities selectively disappear. Check whether those
effects survive restoration from the lake." The owner scoped them as mechanism tests that "would still require a
separate argument connecting those mechanisms to subjective experience". So every O-reading below is reported as
**mechanism evidence only**: a dissociation, never a marker, and never a verdict about experience (POL:1014;
`docs/CONSCIOUSNESS_METHODS.md:101`).

| Id | Owner's arm | Arm(s) it runs on | Control (not the method) |
|---|---|---|---|
| O1 | trained vs untrained at the same size | NEW arm A9: the engine's final topology and unit count, weights at their seeded initial values (no learning applied) | A0-shuf, a weight-shuffled twin of A0 (A0's trained weights permuted within each projection): it keeps the weight statistics and destroys the learned organization, so "trained beats untrained" is not only "trained weights are larger" |
| O2 | targeted vs random growth, matched budgets | A0 vs A6 (reuse) | A6's budget match (units, synapses, growth events) |
| O3 | disrupt specific paths; which abilities selectively disappear | the neuter arms A1, A2, A3c, A3a, A4, read as a PATH x ABILITY matrix (rows: paths; columns: each G2 problem class's held-out score). Candidate information-sharing paths add the two workspaces (`faculties/global_workspace.py`, `faculties/reentrant_workspace.py`; P2 standing adjudication, POL:252-256) as two more rows, if both are on the engine's path at the built G9 (OWED, section 6) | a SHAM neuter per path: the same hook installed, passing the signal through unchanged. A path effect is read only against its sham. "Selective" means a double dissociation, read as an INTERACTION contrast (Fold 1, lens A M5): (p:x minus p:y) minus (q:x minus q:y), one test per path pair, Holm across the path pairs; "costs x and not y" is never read from one significant and one non-significant cell, and "not y" is claimed only by equivalence (TOST) at a registered margin (OWED, section 6 item 4) |
| O4 | do the effects survive restoration from the lake | each O1-O3 contrast re-read after the fresh-process rebuild (G-R9 iv, vi) | the uninterrupted twin (G-R9's control list, PLAN:2331). Read only after #6231's persistence build is GREEN (FOLD1 finding 2), or the gap reads as a P4b red, not as an effect that did not survive |

### 2.3 The two arms the design input found missing (DI :129-212, designed by g9-gaps)

| Id | Arm | How, at the tree | Control (not the method) | Red (refuses the arm) |
|---|---|---|---|---|
| A10 | sleep OFF: no sleep bout starts; growth ON, everything else as A0 | `gate_from(brain, lambda: False)` (`instruments/sleep_pressure.py:305-320`), REUSED; not `Brain.neuter_sleep` (that is the structural part only, `engine/brain.py:3623-3638`) | the TRANSPARENCY twin: the same override replaying the clock's own scheduled gate sequence (sleep stays ON; the harness is the only change) | `_enter_sleep` count over the run: > 0 on A10 exits 3; the same count must be > 0 on A0 and the transparency twin (positive control) |
| A11 | frozen-engine FLOOR: the same events (growth slot, sleep slot, restart), nothing written | COMPOSED from existing switches (DI :187-197); no whole-engine freeze exists | a PLANTED-CHANGE twin: one known weight-row scaling between readings; each drift metric must move off the floor in the right direction | `state_digest` (`instruments/sleep_plasticity_ab.py:221`) of weights + rng equal before and after; a freeze with one write path left open moves it and exits 3 |

A11's floor readings use the same intersection unit-set rule as every engine arm (section 3.3); for a frozen engine
that is trivially the full set, with `n_pruned = n_born = 0` reported. This supersedes DI:211's "full unit set" wording
(Fold 1, lens C C-m4).

Two carried limits. (1) Growth is sleep-gated on the incumbent (`engine/brain.py:3352-3354`), so A10 also stops that
growth; a sleep-only claim is read against A5 as well, and is not made if G3's growth is also sleep-gated (unknown
until G3 is built). (2) If the lake records nothing outside a sleep bout, A10's restart leg is NOT READABLE, never
drift 0. If the panel does not adopt A10: "no claim about sleep's share of drift is made; drift after a sleep bout is
read, and not compared with a no-sleep twin" (FOLD1 finding 6).

## 3. Endpoints

### 3.1 Primary: the engine works (G-R9, PLAN:2331), read on the engine's function

- **E1 (solve, relational, held out).** Per problem: the solved predicate on the normalized held-out score of G5's
  brain-tuned readout (P4d, POL:573), read on the TEST split only (section 2). Statistic per contrast: the per-seed
  PAIRED difference (A0 minus arm) of ONE registered aggregate, one-sided (Fold 1, lens A M4): the mean over the
  contrast's registered problem set of the per-problem normalized test-split score. For G-R9 (i) that set is the
  problem(s) A5 fails, registered before the run; for every other contrast it is all registered G2 problems. So the
  family counts contrasts, not contrasts x problems; per-problem differences are reported descriptively, never tested.
- **The absolute gate, before any arm contrast counts (Fold 1, lens A B1; launcher ROUND 1b (a)).** G-R9 (i) asks the
  engine to solve AT THE BAR and (ii) asks its SOLVE to survive (PLAN:2331); a relative difference alone is reachable by
  an engine that solves nothing, because a neuter that injects random drive (A1, A2, A3c) can push its arm BELOW the
  do-nothing level. So, in order:
  - **G-a (absolute solve).** A0 meets the solved predicate on the registered problem(s), counted per seed: a one-sided
    exact binomial test that A0's per-seed solve rate exceeds a registered floor rate pi0 (OWED, section 6 item 4), its
    power at a registered pi1 included in section 4.4's joint simulation. G-a is tested at the same named looks K1-K4 as
    the legs (section 4.1), with its own Lan-DeMets O'Brien-Fleming spending of alpha_1 = .0303964 (campaign 1 of the 'engine done' series; was .05) on
    the exact binomial; its
    power at pi1 at each stop is computed before data and stated beside its reading (Fold 2, #6589 MINOR-1).
  - **G-b (beats the inert baseline).** A0 > A9 on E1 (paired, one-sided). The inert baseline is A9 (the untrained engine
    at the same size, already an arm): **RULED (integrator D-72, 2026-10-29; section 6 item 14 (b))**; the no-feed
    reservoir is not an arm of this campaign (Fold 2, #6589 MINOR-4).
  - **Damage check, per neuter arm (A1, A2, A3c, A3a, A4).** The arm's E1 must not fall below A9's by more than delta:
    a one-sided non-inferiority test (arm minus A9 > -delta). It is read ONLY at a stop, never at an interim look, and
    "damage" is recorded only on (a) a POWERED failure at a stop (non-inferiority not shown at a stop whose mde for the
    check, at its alpha and power .8, is at or below delta), or (b) a SHOWN inferiority (arm minus A9 < -delta, one-sided
    alpha .05; stays .05: its error can only VOID a contrast, never produce a MET; the non-inferiority test of (a), whose
    error can let a damaged neuter read as an attribution, is a MET component at alpha_1 = .0303964). A non-inferiority not shown at an underpowered stop is not damage: the check reads INCONCLUSIVE and the
    contrast is read as registered, its damage check reported beside it (Fold 2, #6589 MINOR-3; launcher D-72a). A neuter
    recorded as damage reads "damage, not attribution" and its G-R9 (ii) contrast is **VOID (contrast)** (section 5):
    a validity failure of THAT contrast only, never of the campaign (enforcer ruling #6589, ratified D-72a). Each neuter
    is thus read against the inert floor, not only against A0.
  - **If the absolute gate fails** (G-a or L1 A0 > A9 not rejected at a POWERED STOP: a stop at which G-a's power at
    pi1 is >= .8 and L1's mde is at or below delta): the disposition is **NOT MET (ENGINE FLOOR)**, a finding about the
    engine, and every mechanism contrast L2-L8 is NOT TESTED (not tested against a working engine; section 4.1b's NOT
    TESTED protections apply). A non-rejection at an underpowered cap or at an interim look is **INCONCLUSIVE**, never
    ENGINE FLOOR (launcher D-72a, amending D-72; Fold 2, #6589 MINOR-1). It is never VOID: VOID is for validity
    failures only (launcher D-72, 2026-10-29).
  - **Precedence (launcher D-72a).** ENGINE FLOOR is read FIRST and stands regardless of any later neuter's outcome: a
    damage VOID on a later contrast neither replaces nor erases it, and the analyst never chooses between them after
    seeing the data.
- **Contrasts and directions** (registered now; delta per contrast is OWED, section 6 item 4), in the fixed testing
  order of section 4.1:
  - G-R9 (i): ~~A0 > A5 on the problem(s) A5 fails (prospective).~~ **DATED 2026-12-23: need, A0 > N0 and A0 > N0R, both.** Luan
    ruled that the engine need not beat A5 to count as done ("The open question: no"; PLAN row G9's note, PR 173). A0 against A5 is
    reported only while growth restarts the reader. This also governs every other line here that ties G-R9 (i) to A5: the set in
    section 3.1's E1, leg L2 in section 4.1b, and the transport lapse, which now needs a failed **need** leg in a completed run of the
    registered size. L2's new place in the testing order and its sizes are owed to C and D before the freeze. A0 > A6 is the P4d random-growth CONTROL contrast
    (POL:596-597; PLAN:2331 lists random growth in G-R9's control column), not G-R9 (i)'s own wording (Fold 1, C-m1).
  - G-R9 (ii), each attributed separately: A0 > A1, A0 > A2, A0 > A4, and the transport leg A0c > A3c / A0a > A3a
    (section 2.1's keep rule).
  - G-R9 (vii) (Fold 1, lens C C-M1, lens A M4): rule-grown (A0) vs imposed columns (A8-imp), sized like the others.
    For MET: non-inferiority, A0 minus A8-imp > -delta_vii, one-sided. The decision-C red ("scores below", PLAN:2331)
    fires only on a powered one-sided superiority test of A8-imp over A0 at the stop; a result that is neither
    non-inferior nor below reads INCONCLUSIVE for (vii), never a deletion. A8's random-attachment arm (A8-rand) and A7
    (column batches vs single neurons, beside G-R3's T1 red) are reported, not MET legs.
- **Reds that are counts, not contrasts:** G-R9 (iii) the loop reports solved on a constructed unsolvable problem, or
  does not pause at its budget; (iv) a fresh process does not re-solve the saved problem without regrowth or teaching;
  (v) an earlier solved problem regresses past its bound; (vi) the reservoir rebuilt from lake records does not
  reproduce the pre-restart answers. Each is constructed and counted RED before any campaign seed (section 3.4).

### 3.2 Secondary: the owner's four (mechanism evidence only)

O1: A0 > A9 on E1 (= gate G-b, section 3.1; no second test) and A0 > A0-shuf. O2 = the A0 vs A6 control contrast
(no second test, one endpoint). O3: the path x ability matrix of E1 differences, each cell against its sham; reported
as a matrix with the double-dissociation interaction contrasts marked (section 2.2), never collapsed to one number. O4: O1-O3 re-read after the rebuild. None of these
gates T117 beyond what G-R9 already gates.

### 3.3 Secondary: representational drift (HW4 items 1-2; owner 2026-10-25 fold, TASKS:257)

- **D1 (item 1).** A fixed probe set presented before and after (a) a growth step, (b) a sleep bout, (c) a
  fresh-process restart. Reservoir spikes scored by population-vector, ensemble-rate and tuning-curve correlation
  against elapsed events, and RSA-matrix stability (`rsa_drift`). Each reading is taken over the INTERSECTION unit set
  and reports `n_common`, `n_pruned`, `n_born` beside it (FOLD1 finding 3). Every reading is reported against A11's floor.
  Drift is not a pass or fail on the engine; the biology (Deitch, Rubin & Ziv 2021) is a reference SHAPE, not a target.
- **Event (c) is not neutral** (FOLD1 finding 2): restart drift above the floor files a P4b red first. It is read as drift
  only for state the pre-registration NAMES as deliberately not persisted, shown by a control not to be learned state.
  A bit-identical rebuild reads zero by construction, and the restart reading is then NOT READ.
- **D2 (item 2, attribution).** The paired difference (A0 minus arm) of each D1 metric at the event the arm's part acts
  on: A5 at (a), A10 at (b), A3c/A3a and A4 at all three. A1 has no reservoir spikes: NOT READABLE, never zero drift.
- Direction registered now: an arm that removes a writing part (A5, A10) drifts LESS than A0 at that part's event;
  a neutered path (A3c, A3a, A4) is two-sided (no prior direction), so its alpha is halved per side.

### 3.4 Reds counted before any campaign seed (each must fire; one that does not fire halts the campaign)

| Red | Shape | State at `d8b3ef73` |
|---|---|---|
| RSA reader | `tests/test_rsa_drift.py` (`fd987f3f`): rotated cells read 1.0, identical read 1.0, shuffled probes read low, a raw-response mutant fails the rotated case, a flat probe row and a bad shape REFUSE | written, red/green QUEUED (campaign rule 3), never run |
| pv / rate / tuning reader | FOLD1 owed 6's set: identity 1.0; a planted permutation or rate change reads lower; a flat response raises the flag (not `ZeroDivisionError`, not 0.0) | OWED: no shared drift reader exists (DI :101) |
| A10 sleep-off | `_enter_sleep` count, section 2.3 | OWED with the arm's build |
| A11 freeze | `state_digest` equality, section 2.3 | OWED with the arm's build |
| A11 planted change | the floor reader moves by the planted amount | OWED with the arm's build |
| sham neuters (O3) | per path, at the stop: the sham's E1 must be shown equivalent to A0's by TOST at margin delta (one-sided alpha .05 each side; stays .05: secondary O3 family, never in MET); a sham shown different moves VOID for that path (the hook, not the path, moved it); a sham neither equivalent nor different leaves that path's O3 cells INCONCLUSIVE (Fold 1, lens A m2). Before data, a planted non-transparent hook (one known scaling) must read different: that is the red that must fire | OWED with the hooks |
| G-R9 (iii)-(vi) | constructed per PLAN:2331 | OWED; no counted G-R9 red was found by this lane (static read, not a census) |
| A9 untrained | the twin's weight digest equals the seeded init digest | OWED with the arm's build |
| damage check (B1) | a planted damaging neuter (drive injected at a known norm that lowers E1 below A9) must read "damage" at a stop, and its contrast VOID (contrast) | OWED with the hooks |

## 4. Sample size (P1)

This section carries the P1 amendment's fields (POL:183-198). No count in it is a decision. TASKS:257's "S = 8 under
Part F's rule" is NOT carried as a sample size (FOLD1 finding 5; POL:180-182, the E1 incident).

### 4.1 Fields

| Field | Value |
|---|---|
| Measured SD | **OWED: pilot P0.** Per contrast, the SD of the per-seed PAIRED difference (arm minus A0) on shared seeds. A11's floor is NOT the variance source (FOLD1 finding 1; a frozen arm can read SD near 0 and size a tiny n) |
| Pilot P0 | A0c, A0a and EVERY contrast arm (A1-A11, A8-imp, A8-rand, A0-shuf, the O3 shams) on the same pilot seeds, a block disjoint from the campaign's; its seed count is a one-shot whose only job is an SD estimate, so it reports the SD with a bootstrap 95% CI and sizes the campaign at the SD's 80% upper confidence bound (the E1d precedent, `e1d-plan-w-pc2.md:213-218`: SD 0.3097, 95% CI 0.206-0.400, sized at the 80% upper SD 0.345). **Pilot count rule** (Fold 2, #6589 MINOR-4): the pilot's seed count n_p is the smallest n with sqrt((n - 1) / chi2_{.20; n-1}) <= r, the ratio of the SD's 80% upper bound to the point SD, r registered before the pilot (section 6 item 4) |
| Claimed effect (delta) | **OWED before the pilot** (FOLD1 owed 7): one smallest effect of interest per contrast (delta_vii for G-R9 (vii)'s non-inferiority margin included), on the normalized test-split score for E1 and per metric for D2. Chosen by the pre-registration author from the engine's purpose, never from pilot data |
| Power and test | joint P(MET \| delta on every leg) >= .8 (section 4.1b); one-sided alpha_1 = .0303964 per leg (was .05); two-sided (.025 per side, secondary family, unchanged) for D2's neutered-path contrasts |
| Multiplicity | the MET legs are a FIXED-SEQUENCE (gatekeeping) family, section 4.1b; each leg at full alpha_1 = .0303964, the transport leg's two forms at alpha_1/2 = .0151982 each (were .05 / .025). Secondary families (O, D) are sized and reported separately, each with its own Holm correction, and never enter the primary family |
| Fixed-sample target | per leg n0 = ((z_{1-a_leg} + z_{p*}) x SD_upper / delta)^2, rounded up, p* = .8^(1/K) the per-leg power (section 4.1b); the campaign's n0 is the MAX over the legs (every arm runs on every seed) |
| Design | sequential, named looks K1-K4 (renamed from L1-L4 so "L1" names only the leg; Fold 2, #6589 MINOR-2) at 25/50/75/100% of the cap; Lan-DeMets O'Brien-Fleming spending per leg at that leg's alpha; a leg is tested at a look only once every earlier leg has crossed at that look or before |
| Futility | non-binding; it opens only at a look whose mde, computed from the pre-registered SD at the leg's alpha, is at or below delta (POL:191-194); before such a look the campaign continues. The mde is ALSO reported at the campaign's observed SD; if that mde exceeds delta the read is INCONCLUSIVE, not powered (Fold 1, lens A m1) |
| Hard cap | ceil(n0 x the design's inflation factor), JOINT power at the cap >= .8 (section 4.1b). For O'Brien-Fleming at 4 looks the factor is small (about 1.02-1.03); the value used is the one the simulation measures, not this note |
| Stop rule | stop only at a named look, only on a written boundary: every MET leg crossed, or futility on a leg (non-binding), or the cap. A NOT MET or INCONCLUSIVE disposition is decided only at a stop, never at an interim look (Fold 1, lens A m3); seeds added after an unregistered look void the reading |

### 4.1b The conjunction: why fixed-sequence, and the seed cap (Fold 1, lens A B2; launcher ROUND 1b (b))

MET needs EVERY leg to cross. Sized at .8 each, 7 legs give P(MET) near .8^7 = .21 under independence (higher with
the shared A0, still far under .8), and the leg that misses sits at the cap with mde <= delta, so a working engine would
be filed a powered failure more often than a success. Two designs fix this; this draft picks **(ii), fixed-sequence**.

- **The legs, in testing order** (K = 8 E1 legs; G-a and the damage checks are conditions, inside the simulation):
  G-a (absolute solve, binomial) -> L1 A0 > A9 (G-b) -> **L2 A0 > A5, the named PRIMARY contrast (superseded 2026-12-23 by need, see the contrast list)** (G-R9 (i), the
  owner's condition) -> L3 A0 > A6 -> L4 A0 > A1 -> L5 A0 > A2 -> L6 A0 > A4 -> L7 (vii) A0 vs A8-imp non-inferiority ->
  L8 transport, {A0c > A3c, A0a > A3a} at alpha_1/2 = .0151982 each (was .025), passing if either crosses (last, so its split passes no
  alpha onward). The order runs from the absolute gate, through the claim the engine exists for, to the attributions.
- **Why (ii) over (i) (joint power with Holm).** MET is an intersection-union rule: it is claimed only if every leg
  rejects, and an intersection-union test at level alpha needs no split of alpha across its legs (each leg at alpha
  bounds the error of the MET claim at alpha). Holm at alpha/K controls an error MET never makes (claiming "at least
  one leg") and pays for it in seeds. Fixed-sequence keeps each leg at full alpha and STILL controls the family-wise
  error of every individual attribution in the strong sense, because a leg is tested only after all earlier ones
  reject, which is the order MET reads anyway. Per (SD_upper/delta)^2 at joint power .8: Holm at alpha/K needs about
  19.5 (K = 8), fixed-sequence about 12.7 per leg and 15.0 for the transport leg (alpha .025), so about 0.77x the seeds.
- **What (ii) gives up.** A leg after the first failure is NOT TESTED: it is reported descriptively, it is not a null,
  it writes no NULL-RECORD, it deletes nothing, and it cannot lapse transport. A failure early in the order therefore
  leaves the later attributions unread; this is the price of the cheaper cap, and it is stated here before data.
- **A VOID (contrast) leg in the sequence** (Fold 2, #6589 MAJOR-1 (ii)-(iii); enforcer rule adopted, ratified by the
  launcher D-72a). Fixed before data: the VOID leg counts as NOT CROSSED; every later leg is NOT TESTED (with the
  protections above); every earlier leg keeps its verdict, NOT MET (ENGINE FLOOR) included. The VOID leg itself carries
  no verdict and writes no NULL-RECORD. T117 reading: if no powered failure precedes the VOID leg, the campaign reads
  **INCONCLUSIVE** (not VOID, not NOT MET); if a powered failure precedes it, that earlier verdict stands.
- **Per-leg power.** p* = .8^(1/K) = .9725 for K = 8 (z = 1.919). The legs share A0, so they are positively correlated
  and the product is conservative; section 4.4's simulation measures the joint P(MET | delta), with G-a and the five
  damage checks inside it, and raises the cap until it is >= .8. If G-a and the damage checks are counted as legs
  (K = 14, p* = .9842), the multiplier for the transport leg becomes about 16.9.
- **The seed cap that results** (it feeds owner question #6514). Analytic starting point, before the simulation:
  cap = ceil(1.03 x 15.04 x max_leg (SD_upper / delta)^2), the transport leg setting the max. At SD_upper/delta = 1,
  1.5, 2: **16, 35, 62 seeds** (K = 14 sensitivity: 18, 40, 70; Holm alpha/8 for comparison: 21, 46, 81). The ratio is
  unknown until the pilot measures SD (section 6 item 5), so no number here is a decision. At about 23-25 arm runs per
  seed (section 4.2), 16 seeds is about 370-400 engine runs and 62 seeds about 1,430-1,550. The 16 / 35 / 62 cap and
  the 23-25 runs per seed assume design (beta) (section 2.1); under (alpha) both are re-derived (about 15 more runs per
  seed, section 4.2) before freeze (section 6 item 14 (a); Fold 2, #6589 MINOR-4).
| Simulated before data | yes, OWED (section 4.4) |

### 4.2 Cost disclosure

One seed of G9 is a whole engine run per arm. Under design (beta) (section 2.1), counted (Fold 1, lens C C-m6): A0c,
A0a, A1, A2, A3c, A3a, A4, A5, A6, A7, A8-imp, A8-rand, A9, A0-shuf, A10, A10's transparency twin, A11, A11's
planted-change twin (18), plus 5-7 O3 shams: **about 23-25 arm runs per seed** before the O4 rebuild leg. Design
(alpha) adds about 15 more. If the cap is beyond what the host can run, the answer is NOT a smaller habitual S: the campaign is
expected to read INCONCLUSIVE at that S, and the owner decides (section 6 item 7; ANSWERED 2026-10-29: fund the runs to the cap,
last section). A fixed one-shot count is allowed
only with its power stated before data (POL:195-196).

### 4.3 P8 null-scale axis (POL:944-994)

Each null writes one `NULL-RECORD:` line (units the method acted on, ticks per run, seeds, mde, re-test state).
The axis each contrast scales with, named here (the author names it; a disputed axis is decided by the author with a panel review, POL:955-957):

| Contrast | Axis | Why |
|---|---|---|
| G-a, L1 (A0 vs A9): NOT MET (ENGINE FLOOR) (Fold 2, #6589 MINOR-2) | grown units (the engine as a whole) | the floor is a finding about the whole engine, whose capacity is its grown population |
| A5, A6, A7, A8, O1, O2 (growth, organizing unit, wiring, training at size) | grown units | capacity mechanisms |
| A1, A2 (reservoir, feed) | grown units fed | the path's capacity is the fed population |
| A3c, A3a (transport), A4 (return) | ticks per run | the effect is learned through the path over time |
| A10 (sleep), D1/D2 drift | sleep bouts (ticks) | a consolidation mechanism scales with bouts |

Owner-drawn parts (the two networks, the reservoir, the return path) are never deleted after a null result: implementation
reverted, not claimed, owner decides, NULL-RECORD still written (POL:598). A decision-C part (A7, A8) is deleted only
after the one 10x re-test (POL:598, 955). An underpowered result is INCONCLUSIVE, never a null (POL:971-974).

### 4.4 The simulation check (before any campaign seed)

On the pilot's paired-difference distributions (resampled, centered for the null), with the legs' observed
correlation kept: a planted null on any subset of legs keeps each leg's false-positive rate at or below its alpha and
the family-wise rate at or below alpha_1 = .0303964 (was .05) under the fixed-sequence group-sequential order (section 4.1b);
the IUT cases are planted too (enforcer #7055 / #7114): G-a's null alone true (A0's rate at pi0, every leg at delta) gives
P(MET) <= alpha_1, and so does each damage check planted alone at its non-inferiority boundary; a planted effect of
size delta on EVERY leg (G-a at pi1, every damage check at its null) gives **joint P(MET | delta) >= .8** by the cap,
reported as the design's power (Fold 1, lens A B2); the probability of every outcome (MET at each look, futility,
uncrossed cap, NOT TESTED legs, INCONCLUSIVE, NOT MET (ENGINE FLOOR), VOID (contrast) by damage) is reported, and
P(VOID (contrast)) per neuter under the planted effect is reported beside the design's power (Fold 2, #6589 MAJOR-1 (v)). A design that fails the simulation is redesigned before data, not run.

## 5. Disposition, fixed in advance, and what "engine finished" means

Per primary contrast, and then for the campaign:

| Outcome | Rule | What it means for T117 |
|---|---|---|
| **MET** | the absolute gate holds (G-a and L1, section 3.1), no damage check records damage (section 3.1), every MET leg L2-L8 crosses its boundary in the registered direction (L7 = G-R9 (vii) non-inferiority; L8 = at least one transport form), no G-R9 (iii)-(vi) count red fires, every section 3.4 red fired before data | T117's condition holds: "the engine can work" (P4d, POL:595) is met at the measured scale, and transport stands. The box may be ticked with the closing record. **Nothing beyond T117's wording is claimed**: no mechanism is credited outside its own contrast, the O-readings are mechanism evidence only, and no claim about experience is made (POL:1014) |
| **NOT MET (ENGINE FLOOR)** (own row: Fold 2, #6589 MINOR-2) | read FIRST (precedence, D-72a): G-a or L1 (A0 > A9) not rejected at a POWERED STOP (G-a's power at pi1 >= .8, L1's mde <= delta, section 3.1); a non-rejection at an underpowered cap or an interim look is INCONCLUSIVE, not this row (D-72 amended by D-72a). It stands whatever any later neuter's outcome | T117 stays OPEN (owner #6513): the measured failure of the engine as a whole is recorded, the engine routes to more work,
and the next campaign spends alpha_2. L2-L8 are NOT TESTED: section 4.1b's protections cover them (no NULL-RECORD, nothing deleted, transport not lapsed). One NULL-RECORD is written on the engine-floor axis (section 4.3) |
| **NOT MET, powered** | decided only at a stop: a tested leg's boundary is not crossed (or futility taken) at a look whose mde <= delta at BOTH the pre-registered and the observed SD, or a G-R9 (iii)-(vi) count red fires, or (vii)'s powered superiority test of A8-imp over A0 fires. Legs after the failing one are NOT TESTED (section 4.1b) and carry no verdict | T117 stays OPEN (owner #6513, last section: only MET counts toward engine done): the measured failure is recorded, its
NULL-RECORD written, and the engine routes to more work; a later G9 campaign spends the next alpha of the series (last section).
Per part: an owner-drawn part is reverted, not claimed, owner decides; a decision-C part whose deciding test reds is deleted after its 10x re-test and the owner told; transport lapses only if G-R9 (i) fails (since 2026-12-23: its need leg, never a tie or loss against A5) or both forms' neuters are shown to change nothing by TOST at delta (section 2.1's keep rule; POL:595-600); a decision-C part is deleted only on its own TESTED, powered red, never on a NOT TESTED leg. Every null writes its NULL-RECORD |
| **INCONCLUSIVE (underpowered)** | the cap is reached, or futility read, with mde > delta | NOT a null (POL:971-974). The engine is NOT finished: T117 stays open, nothing is deleted, the mde is reported, and the owner decides whether to fund the powered count (ANSWERED 2026-10-29: funded; the campaign runs to
its cap, last section). With the cap funded, an INCONCLUSIVE can arise only three ways: a VOID (contrast) leg with no preceding powered failure (row below); or, at
the cap, the measured SD exceeds the
SD_upper the cap was powered for, or the futility rule stops with mde > delta |
| **VOID (contrast)** (Fold 2, #6589 MAJOR-1; ruled by the enforcer, ratified D-72a) | a neuter recorded as damage at a stop (section 3.1: a powered failure of its non-inferiority check, or a shown inferiority): "damage, not attribution", a validity failure of THAT contrast only | that leg carries no verdict and writes no NULL-RECORD; in the fixed sequence it counts as not crossed, later legs are NOT TESTED, earlier legs keep their verdicts, NOT MET (ENGINE FLOOR) included (section 4.1b). T117 reads INCONCLUSIVE when no powered failure precedes the VOID leg. Repair: a rebuilt neuter on a fresh seed block the integrator claims, paired with A0 re-run on that block |
| **VOID** (campaign) | validity failures only (D-72): a section 3.4 red did not fire, a sham was shown to move E1, the A11 digest moved, A10's sleep count > 0, a look was taken off-plan, or #6231's persistence gap unresolved for event (c) | no verdict. A defect found before any campaign seed is exposed is repaired by a dated addendum on the same seeds; after any exposed seed, only a new pre-registration on a fresh block the integrator claims |

The owner's standing order counts the engine done as "all rows + G9 on origin/main". This draft reads "G9" there as
**a G9 disposition of record on origin/main**; whether an INCONCLUSIVE or NOT MET disposition counts as "done", or only
MET does, is the owner's to say (section 6 item 8). **ANSWERED by the owner 2026-10-29 (#6513; see the last section): only
a MET disposition counts.** A NOT MET or INCONCLUSIVE G9 means more engine work, not a close. Under no outcome does this campaign
promote anything past T117.

Conflict disclosed (Fold 1, lens C C-m3: three sites, not one). DI's g9-gaps addenda at `d8b3ef73` make the frozen
floor the variance source at THREE places: `DI:172` (addendum A: sleep-off SD "from the frozen-engine pilot (section
B)"), `DI:185-186` ("the only arm that yields the PILOT SD") and `DI:207-210` (addendum B: "the floor arm IS the
pilot"). FOLD1 finding 1 (`097944a5`) supersedes DI's earlier lines with "the frozen-engine arm is the noise floor
only, never the variance source"; FOLD1 never saw the addenda (sibling branches). DI:211's full-unit-set floor is also
superseded here (section 2.3). This draft follows FOLD1 (section 4.1). **RULED (integrator D-72, 2026-10-29; section 6
item 14 (c)):** the floor arm is not the pilot; FOLD1 finding 1 governs the three addendum sites at the merge, since
FOLD1 is not on this base (Fold 2, #6589 MINOR-4).

## 6. Owed before freeze

| # | Item | Needs a run? |
|---|---|---|
| 1 | G9's engine built: G1(c), G3, G5, G6 landed (PLAN:2057), and T117a ticked (the reservoir join bound into the live grower; it GATES the first pilot, launcher D-92), then A0c, A0a, every arm A1-A11, A8-imp, A8-rand, A0-shuf and the O3 sham hooks built, each with graph-exists dispositions (P2: reuse `gate_from`, `state_digest`, `rsa_drift`) | build, no campaign run |
| 2 | Section 3.4's reds counted RED (including the queued `tests/test_rsa_drift.py`), logs with the command on line 1 | YES (tests; after the campaign holds the host) |
| 3 | The shared drift reader (pv / rate / tuning + `rsa_drift` moved in, one unit-set rule agreed with #6244; FOLD1 finding 3, FOLD1 owed 5) | build + its reds (YES) |
| 4 | Registered before the pilot (author choice): per-contrast delta and delta_vii (FOLD1 owed 7); G-a's floor rate pi0 and its planned rate pi1; the pilot's SD-bound ratio r (section 4.1's pilot count rule); the budget B (section 2); the train/validation/test split rule and sizes; O3's equivalence margin | no (author choice) |
| 5 | Pilot P0 on a disjoint seed block: paired-difference SD per contrast, bootstrap CI | YES |
| 6 | n0, the cap, the look sizes, then the section 4.4 simulation (joint P(MET \| delta) >= .8) | YES (simulation; no brain) |
| 7 | Owner (#6514): if the cap (section 4.1b: 16 / 35 / 62 seeds at SD_upper/delta = 1 / 1.5 / 2, about 23-25 arm runs per seed) exceeds host capacity, accept an expected INCONCLUSIVE, fund the runs, or narrow the primary family. **ANSWERED 2026-10-29: fund the runs** (last section) | no (owner answer) |
| 8 | Owner: does a NOT MET or INCONCLUSIVE G9 disposition count as "G9 on origin/main" for "engine done"? **ANSWERED 2026-10-29: no, only MET** (last section) | no (owner answer) |
| 9 | Panel: adopt A10 (sleep-off) and A11 (floor) into PLAN:2043-2053 and TASKS:257, and correct TASKS:257's self-contradicting "sleep OFF" note (FOLD1 finding 10); adopt A9 (O1's untrained twin and the inert baseline), A0-shuf, A0c/A0a and the O3 shams likewise; remove "S = 8 under Part F's rule" from PLAN:2055 and TASKS:257 (Fold 1, lens C C-m8; POL:180-182) | no (panel + integrator edit) |
| 10 | O3's workspace rows: are both workspaces on the engine's path at the built G9? (read the built tree) | no (static read after the build) |
| 11 | #6231's persistence build GREEN before event (c) and O4 are read, or E.2's named-not-persisted list written | build (YES for its tests) |
| 12 | Seed blocks claimed on the board by the integrator (pilot block and campaign block, disjoint) | no |
| 13 | The policy-enforcer and the panel review this draft; folds append below a dated heading | no |
| 14 | Integrator rulings (Fold 1): (a) design (alpha) or (beta) for the non-transport arms' transport form (section 2.1): **OWED**, decided before the freeze from pilot cost only; the cap and runs per seed are re-derived if (alpha) (section 4.1b); (b) **RULED (D-72)**: A9 is the inert baseline (section 3.1); (c) **RULED (D-72)**: the floor arm is not the pilot, and FOLD1 finding 1 governs DI:172, :185-186, :207-210 and DI:211 at merge (section 5) | (a) no (integrator ruling); (b), (c) done |
| 15 | Owner: confirm the four causal-organization arms (O1-O4) as secondary, non-gating mechanism evidence; the owner's memory calls them arms "for G9's deciding campaign" (lens C note) | no (owner answer) |

Dated 2026-12-11 (C+D joint ruling, register item ii; written by the join-caller thread, PR 31): T117a NOT bound: G9 pilots run with joins off (born 256 pool); if a contrast later adopts joins, G9 re-gates on G9_POOL_WIDTH_CHANGED first. Item 1's "T117a ticked ... GATES the first pilot, launcher D-92" is withdrawn: D-92 need not wait on T117a. Each G9 pilot row records the pool's join count, which must be 0; a non-zero count refuses the row via G9_POOL_WIDTH_CHANGED. Reasons: the join stays unwired on the live path until a contrast exists (2026-12-05 11:33Z), and the join coin's retention cost is signed HARM (docs/handoff/join-dose/confirm/RESULT-1211.md).

## Fold 1, 2026-10-29 (lane fold-g9; panel lens A #6524, lens C #6528; launcher ROUND 1b)

Docs only: nothing run. Per-finding dispositions: `lanes/engine-1024/fold-g9-row/FOLD.md`. Changes:

1. Header: fold note; FOLD1 citations read "finding n" / "owed n" (C-m2), corrected at sections 2.3, 3.4, 4.1, 6.
2. Section 2: equal compute = one registered budget B per arm, compute used reported (A-M2); train/validation/test
   splits, the loop never queries the test split (A-M1).
3. Section 2.1: A0 split into A0c / A0a, each with its own neuter twin; written P2 keep rule; "changes nothing" =
   TOST at delta for both forms (A-M3). A3a disclosed as not norm-matched (C note). Design (alpha)/(beta) OWED (item 14).
4. Section 2.2: A0-shuf named (C-m5); O3 double dissociation as an interaction contrast, Holm over path pairs, "not y"
   by TOST (A-M5).
5. Section 2.3: A11's floor uses the intersection rule (trivially full set); supersedes DI:211 (C-m4).
6. Section 3.1: E1 read on the test split, one registered aggregate per contrast (A-M4); the absolute gate G-a / G-b
   and a per-neuter damage check against A9 before any contrast counts (A-B1, ROUND 1b (a)); A0 > A6 labelled the P4d
   control contrast (C-m1); G-R9 (vii) sized as non-inferiority with a powered superiority red (C-M1, A-M4).
7. Section 3.2: O1 reuses G-b; O2 relabelled; O3 interaction contrasts.
8. Section 3.4: sham red given a TOST margin and a planted positive (A-m2); damage-check red added (A-B1).
9. Section 4.1: pilot arm list and the e1d precedent wording corrected (C note); joint power; fixed-sequence; mde at the
   observed SD too (A-m1); NOT MET only at a stop (A-m3).
10. New section 4.1b: fixed-sequence gatekeeping chosen over Holm joint power, with the reason, the cost (NOT TESTED
    legs), per-leg power .9725, and the seed cap 16 / 35 / 62 at SD_upper/delta = 1 / 1.5 / 2 (A-B2, ROUND 1b (b)).
11. Section 4.2: arm runs per seed counted, 23-25 (C-m6). Section 4.4: joint P(MET | delta) >= .8 reported (A-B2).
12. Section 5: MET / NOT MET / VOID rows rewritten for the gate, damage, NOT TESTED legs and the keep rule; the
    conflict disclosure names three DI sites and is OWED to the integrator (C-m3, brief step 4).
13. Section 6: items 1, 3, 4, 6, 7, 9 extended (C-m8: remove "S = 8"); items 14 (integrator rulings) and 15 (owner) added.
14. Declined: C-m7 (`brain.py:3352-3354` holds at `c4c10b28`: `def _sleep_tick` is :3352, "Growth is thus sleep-gated"
    is :3354), see FOLD.md.

## D-72 (integrator, 2026-10-29; commit fbd29d67, #6553)

Recorded here after the fact (Fold 2, #6589 NIT: the edit was inline with no dated entry). Changes made by the integrator:

1. Section 3.1: a failed absolute gate (G-a, or L1 A0 > A9) is NOT MET (ENGINE FLOOR), L2-L8 uninterpretable, never VOID;
   VOID covers validity failures only.
2. Section 5: the NOT MET row carries ENGINE FLOOR; the VOID row is restricted to validity failures.

## Fold 2, 2026-10-29 (lane fold-g9 round 2; enforcer policy lens #6589; launcher D-72a)

Docs only: nothing run. Per-finding dispositions: `lanes/engine-1024/fold-g9-row/FOLD.md` (Fold 2 table). Changes:

1. Section 3.1, G-a: tested at looks K1-K4 with its own O'Brien-Fleming spending; power at pi1 stated per stop (MINOR-1).
2. Section 3.1, G-b: A9 RULED the inert baseline (D-72, item 14 (b)); the no-feed alternative removed (MINOR-4).
3. Section 3.1, damage check: read only at a stop; damage = a powered failure or a shown inferiority, else INCONCLUSIVE
   (MINOR-3, D-72a); its consequence is VOID (contrast), never campaign-wide (MAJOR-1).
4. Section 3.1, absolute gate: NOT MET (ENGINE FLOOR) only at a POWERED STOP, else INCONCLUSIVE (MINOR-1; D-72 amended by
   D-72a); "uninterpretable" relabelled NOT TESTED (MINOR-2); precedence: ENGINE FLOOR read first and stands (D-72a).
5. Section 3.4: damage red reads at a stop and yields VOID (contrast).
6. Section 4.1: pilot count rule (ratio r of the SD's 80% upper bound to the point SD; MINOR-4); looks renamed K1-K4
   (MINOR-2).
7. Section 4.1b: a VOID (contrast) leg = not crossed, later legs NOT TESTED, earlier legs keep verdicts, T117 reads
   INCONCLUSIVE when no powered failure precedes it (MAJOR-1 (ii)-(iii)); cap and runs per seed assume (beta),
   re-derived under (alpha) (MINOR-4).
8. Section 4.3: engine-floor axis row (grown units, the engine as a whole) (MINOR-2).
9. Section 4.4: P(VOID (contrast)) per neuter reported under the planted effect (MAJOR-1 (v)).
10. Section 5: own NOT MET (ENGINE FLOOR) row with NOT TESTED protections for L2-L8 (MINOR-2); VOID split into VOID
    (contrast), with its sequence effect, T117 reading and repair (MAJOR-1 (i)-(iv)), and campaign VOID; the conflict
    disclosure's item 14 (c) marked RULED (MINOR-4).
11. Section 6: item 4 adds the pilot ratio r; item 14 (b), (c) RULED, (a) OWED from pilot cost only (MINOR-4).
12. This file: the D-72 entry above (NIT).

## Owner answers, 2026-10-29 (relayed by the launcher from the owner's chat, transcript e49a47ce; integrator fold, pre-data)

- **#6513 (section 6 item 8), verbatim:** "a NOT MET or INCONCLUSIVE G9 does not count towards Engine done, you should start a
  research and debate loop right using /webgrab right away if you run into any novel problems." So "engine done" needs a G9
  **MET** disposition of record on origin/main. NOT MET (ENGINE FLOOR included) and INCONCLUSIVE route to more engine work.
  The second clause is a standing order for every novel problem this campaign meets. (Integrator's reading, not owner words:
  a research lane using webgrab plus a multi-lens debate, started before a fix is built.)
- **#6514 (section 6 item 7), verbatim:** "Fund more runs". If the powered cap of section 4.1b exceeds what this host runs in a
  working session, the campaign runs to that cap on this host with a longer wall-clock (approved). It does NOT narrow the
  primary family or accept an expected INCONCLUSIVE in place of the cap. (Launcher's binding reading, relayed to duo A
  2026-10-29, not owner words: any PAID cloud compute still needs the owner's confirmation of the exact spend first.) Section
  4.2's "the owner decides" is thereby decided. Owner-answer board records: #6959 (#6513), #6960 (#6514), provenance #6961.
- CORRECTED (enforcer #7023 MAJOR-1): #6513 DOES change a decision rule. With MET the only exit to engine done, a NOT MET or
  INCONCLUSIVE leads to more engine work and then a further G9 campaign, and k campaigns at .05 each would give up to 1 - .95^k
  false MET for ONE decision. **Integrator ruling (2026-10-29, the same rule as launcher D-82 for A_ii; ACCEPTED by the
  launcher, D-83, @8a4218c7):** G9 campaigns form ONE open-ended alpha-spending series for the decision 'engine done'. Campaign i
  claims at family-wise alpha_i = .05 x 6/(pi^2 i^2) (.0304, .0076, .0034, ...; the series sums to .05). This campaign is i = 1:
  every '.05' of section 4 (the fixed-sequence legs at full alpha, the transport forms at alpha/2) is read at alpha_1 = .0303964
  (transport forms at .0151982 each), and the cap of section 4.1b is re-derived at alpha_1 before freeze. The owner approved more
  runs. A later campaign after an engine change is NOT a new family: the decision it serves is the same. Section 5's NOT MET
  row no longer closes T117. The draft stays pre-freeze.
- **Scope of alpha_i (enforcer #7055 MAJOR-1).** MET is an intersection-union conjunction, so its false-MET rate is bounded by
  the alpha of whichever component's null is true. EVERY test whose type I error can produce a false MET runs at alpha_i: the
  fixed-sequence legs L1-L8 (transport forms at alpha_i/2), G-a (its own OBF spends alpha_i), and each damage check's
  non-inferiority test. Tests whose error can only VOID a contrast, lapse transport, or move a secondary family keep .05,
  each with that reason in place: the shown-inferiority test (section 3.1), the transport-lapse TOST (section 2.1), the sham
  TOSTs (O3) and the O and D families. Section 4.4's joint simulation runs G-a and the damage checks at alpha_1.
- **Which campaigns spend a slot.** Any campaign that exposes a confirmatory seed spends its alpha_i slot, whatever it reads
  (MET, NOT MET, INCONCLUSIVE, or a VOID after exposure). A VOID before any seed is exposed does not.
- **ACCEPTED by the launcher (D-83).** The cost, stated plainly (launcher D-83's addition). Section 4.1b's analytic starting point
  cap = ceil(1.03 x m x (SD_upper/delta)^2), with m = (z_{1 - alpha_i/2} + z_{p*})^2 for the transport leg (alpha_i/2 per form),
  z_{p*} = 1.9188 (p* = .8^(1/8)), and 23-25 arm runs per seed (section 4.2, design (beta)). Stdlib `statistics.NormalDist`,
  this commit's integrator; the alpha = .05 row reproduces section 4.1b's 16 / 35 / 62 exactly (the positive control):

  | Campaign | family alpha | transport form | m | cap at SD_upper/delta = 1 / 1.5 / 2 | arm runs (23-25 per seed) |
  |---|---|---|---|---|---|
  | (old, .05) | .0500000 | .0250000 | 15.04 | 16 / 35 / 62 | 368-400 / 805-875 / 1,426-1,550 |
  | 1 (this) | .0303964 | .0151982 | 16.68 | 18 / 39 / 69 | 414-450 / 897-975 / 1,587-1,725 |
  | 2 | .0075991 | .0037995 | 21.05 | 22 / 49 / 87 | 506-550 / 1,127-1,225 / 2,001-2,175 |
  | 3 | .0033774 | .0016887 | 23.52 | 25 / 55 / 97 | 575-625 / 1,265-1,375 / 2,231-2,425 |

  These are planning numbers before the pilot measures SD (section 6 item 5); the simulation of section 4.4 sets the frozen cap.
  Each later campaign costs more seeds for the same effect, and that cost is the price of controlling one decision's false-MET
  rate at .05 overall.

## Re-cut R1, 2026-12-05: THE reservoir named (DRAFT, pre-data; owes both cloud reviewers)

Written by the CI1 lane at the coordinator's routing (engine list item 15). Docs only; nothing run. Code anchors read on
the landing branch `claude/project-thread-1sesx2` (PR 18) at its 2026-12-05 head; F32 anchors on
`claude/f32-posed-fork-1205`. Neither is on `main`, so every anchor below is re-read at freeze. Earlier sections are not
edited; where they say "the reservoir" this section says which pool that is.

**Owner ruling cited (no new owner value is picked here).** Luan, 2026-12-05 01:19Z, project chat, item 5 ("is the
every-tick reservoir 'the' reservoir ... Recommended yes"): "I approve all as recommended". Recorded in
`docs/handoff/RULING-THE-RESERVOIR-1205.md` (commit da71c11c). Same day, relayed by the coordinator: posed problems read
the reservoir through a per-episode copy, never the live pool, and keep-or-reset of that copy is measured first (F32).

### R1.1 Which pool every section means

- THE reservoir = `Brain.reservoir`: the pool `make_reservoir(seed)` builds in `Brain.__init__` and the default tick
  drives (since D14). It is persisted as the lake record `reservoir_pool.json` (`brain.reservoir_carrier`: binding,
  tick count, the pool's continuation, the KernelTick runtime and the pool fingerprint) and restored in a new process
  by `Brain._restore_reservoir` -> `restore_reservoir(rec, seed)`, which refuses a malformed or foreign record and one
  whose restored pool does not reproduce the recorded fingerprint.
- Section 1's "a FRESH PROCESS rebuilds the reservoir from lake records" and 3.1 red (vi) mean that restore path,
  not a re-draw from the seed. Section 3.3's drift reads score `Brain.reservoir`'s spikes.
- A1 ("reservoir removed") cuts `Brain.reservoir` out of the path; A2 ("feed neutered") drives `Brain.reservoir` with
  the norm-matched random units. No arm constructs a second pool.
- G3's feed (`growth/feed_readout.py::join_fed_unit`, gated by T117a, section 6 item 1) grows THIS pool, so the pool's
  unit count N can rise during a run (R1.4).

### R1.2 Posed episodes read a per-episode copy

Every posed-problem read in every arm reads a per-episode copy of `Brain.reservoir` (F32's fork), never the live pool.
F32's registered carried-vs-reset probe read RESET at 92af39d4 (6 seeds 9100-9105 x 5 Part D cells, RSTDP_D held-out
accuracy, mean(carried - reset) = -0.116, 2 SE 0.064). F32's addendum-1 rerun on dev seeds 9060-9070 (n 11) read mean(carried - reset) = -0.1205, SE 0.0210
(PR 30, dc3d7394). The retirement A/B of the posed-door pools is described as "no regression shown" (underpowered
against 0.05), never as equivalence. That commit is unmerged and its review is F32's; G9 takes F32's
LANDED rule by reference and re-cites its commit at freeze. If F32 lands a different rule, this paragraph follows it.
The pools that posed doors build for themselves (`readout/posed_problem.py::OwnedPartDReader` and any other door that
constructs a reservoir) retire under F32's own build and gate (engine list item 4); G9's freeze waits on that
retirement, because until it lands an arm could read a second pool.

### R1.3 New reds (added to section 3.4; each fires on a constructed case before any campaign seed)

| Red | Fires when | Planted case |
|---|---|---|
| R-ONE-POOL | an A0 run holds more than one live reservoir (fork copies counted separately, by their own tag) | a posed door that builds its own pool |
| R-FORK-ISOLATION | a posed episode changes the live `Brain.reservoir` fingerprint | an episode run on the live pool instead of the copy |
| R-REBUILD-RECORD | the fresh-process re-solve runs on a pool not restored from `reservoir_pool.json` | the record deleted before restart: `_restore_reservoir` must report it (not silently re-draw from the seed), and red (vi) must fire |
| R-WIDTH-FOLLOWS-N | a width check passes on a pool whose N differs from the width it checks | one `join_fed_unit` on the pool, then a 256-wide feed column |

### R1.4 The pool-256 width checks are re-derived against THE reservoir

Today two checks hard-code 256, the value `make_reservoir`'s N has now: `growth/growth_loop.py` ("G9_POOL256_WIDTH:
explicit projection column required", `len(entry["feed"]) == 256`) and `readout/posed_problem.py`
("G9_POOL256_WIDTH: explicit float64 pool256-by-grown feed"), plus G5's `PD_H = 256` in
`instruments/g5_part_d_cells.py`. Under R1.1 the width is `Brain.reservoir`'s N at the episode, because (a) the feed
grows the pool and (b) the reservoir input-widening row (RIW) may change N (256 or 2048). Proposal for the reviewers:
the checks read N from the pool, and R-WIDTH-FOLLOWS-N is their red. The code change belongs to the thread that owns
the G3 feed caller (engine list item 3); `PD_H` changes only through G5's own amendment, as the ruling note says.

### R1.5 Candidate seed key

Grown candidate u of base seed s draws the stream keyed `"g9:candidate:<s>:<u>"` (2ac796e6 on PR 18, unmerged; the
old `s + u` scheme made candidate u of seed s and u-1 of seed s+1 the SAME stream, so paired seeds were near-copies).
Section 4's paired SDs assume the new key; a pilot run on the old key is not a P1 source.

### R1.6 Values this re-cut does NOT pick (flagged)

- G9 seed blocks (section 6 item 12): still the integrator's claim on the board. Added constraint: every brain seed
  lies in [0, 999999] (`brain.RESERVOIR_SEED_MAX`; `make_reservoir` refuses outside it), disjoint from SEEDS.md's
  registered blocks and from F32's 9100-9105.
- RIW's state at freeze (N 256 vs 2048, N_IN 64 vs 700): named as a freeze dependency beside T117a; G9 does not
  choose it.
- Owner items unchanged by this re-cut: the cap (#6514, section 6 item 7), the problems and budget B (item 4), the
  (alpha)/(beta) transport form (item 14, integrator).

### R1.7 Added to section 6 (owed before freeze)

15. F32's fork rule landed on `main`, its commit cited in R1.2; posed-door pools retired (item 4 of the engine list).
16. The width checks of R1.4 read N from `Brain.reservoir`, with R-WIDTH-FOLLOWS-N firing.
17. 2ac796e6 (candidate key) on `main`.
18. The four R1.3 reds counted RED on their planted cases.
19. Both cloud reviewers' acks on this re-cut.

### R1.8 Review fold 1 (2026-12-05; both cloud reviewers CONFIRM R1 as pre-data, with these additions)

- **Grower build frozen against (A1).** G9 freezes against the ONE grower of PR 23 as landed on `main` (as described in
  review: admission at adoption, a per-refit candidate stream, candidates wait for a later sleep), re-cited by commit at
  freeze. A candidate still PENDING at the save is NOT part of the fresh-process recall: the restart re-solves with the
  adopted units only, and a pending candidate that is adopted after the restart counts as regrowth (section 1 forbids it
  in the recall leg). Any pilot P0 SD comes from that fixed grower; an SD measured on an earlier grower is not a P1 source.
- **The copy at scale (A2).** Whether the per-episode copy shares the pool's weights and copies only running state, or
  deep-copies the weights too, is F32's build fact, not fixed here. It is an OWED scale item (section 6 item 20): at the
  registered N, the copy's bytes and time per episode are measured and reported beside the cost disclosure (4.2).
- **What RESET means for G9 (A3, B4).** With a reset copy per episode, nothing accumulates in reservoir state between
  posed problems; carry between problems runs only through grown units and lake records. So arm A1 and the drift reads
  of 3.3 test the pool's STRUCTURE (its wiring and grown units), never its running history, and no G9 sentence credits
  carried reservoir state.
- **Budget B (A).** B is a fixed external value per problem, set before any seed, that the brain cannot read or change.
  No per-generation shape is added for a later row.
- **Candidate key unique in the lake (B1).** `"g9:candidate:<s>:<u>"` repeats if u restarts from 0 in a later pass on
  the same lake. The key must name something unique in the lake (the ledger batch or the unit id). New red
  **R-KEY-UNIQUE**: two passes on one lake share no candidate stream (planted: a second pass whose u restarts at 0).
  The code change belongs to the thread that owns 2ac796e6 (PR 18); section 6 item 17 waits on it.
- **Width after growth (B2).** R-WIDTH-FOLLOWS-N reads N from the per-episode copy, not the live pool. A readout saved
  at an old N, once N has grown, is refused by name (never padded or truncated) and re-solved at the new N; the refusal
  is part of R-WIDTH-FOLLOWS-N's planted case. **R-REBUILD-RECORD extended:** after one `join_fed_unit`, the
  fresh-process restore reproduces the grown N and the grown pool's fingerprint.
- **F32's figure per seed (B3).** At freeze R1.2 cites F32's RESET read per SEED (6 seed means), with the SE taken over
  seeds; the 2 SE 0.064 quoted above may treat 30 cell-runs as independent and is not cited as the decision figure.
- **Later harness reuse (B).** If a later row reuses G9's harness per generation, those runs are not G9 campaigns and
  spend none of G9's alpha slots.
- **Owner values (both reviewers agree):** the cap (#6514, section 6 item 7), the problems and budget B (item 4), and
  freezing at N = 256 without RIW's result are Luan's. Seed blocks and the (alpha)/(beta) form are integrator-level.
- Added to section 6: **20.** the copy's bytes and time per episode at the registered N; **21.** R-KEY-UNIQUE counted
  RED on its planted case.
- **Correction to R1.6 and the owner-values line above (author, same day, read against this file):** the cap is NOT open.
  #6514 was answered by Luan on 2026-10-29 ("Fund more runs"; section "Owner answers, 2026-10-29"): the campaign runs to
  the powered cap that section 4.4's simulation sets from the pilot SD, re-derived at alpha_1 (planning 18 / 39 / 69 seeds
  at SD_upper/delta = 1 / 1.5 / 2); only paid cloud compute needs a further owner yes. Section 6 item 4 (delta, pi0/pi1,
  r, budget B, the split rule, O3's margin) is marked "author choice" in section 6, not an owner value; it is drafted with
  G2's registered problems and the pilot's cost, before the pilot. The one owner value R1 adds is freezing at N = 256
  without RIW's result.

### R1.9 Review fold 2 (2026-12-05; reviewer C CONFIRM at 1ddb96e4, landing code at 062796df, six conditions)

- **C1. Restoring a GROWN pool is unbuilt.** `restore_reservoir` rebuilds on `make_reservoir(seed)` and requires
  `len(fired) == pool.n` and an equal params crc, so after one `join_fed_unit` the record is refused and
  `Brain._restore_reservoir` keeps a fresh 256-unit pool and returns only a note; `rebuild_joined_pool` has no caller in
  Brain. R1.1's "restored in a new process" holds only for an UNGROWN pool today. Added to section 6 as item 22, GATING
  THE PILOT: the fresh-process restore of a pool grown by `join_fed_unit` is built and reproduces the grown N and
  fingerprint.
- **C2. R-REBUILD-RECORD reads the restore note.** `_restore_reservoir` never raises on an absent, refused or unreadable
  record; it returns a note. The red fails unless that note is None. Planted cases: (a) the record deleted, (b) the
  record corrupted (one byte), (c) a pool with ONE joined unit saved and restored (must reproduce N and fingerprint once
  item 22 lands; until then it fires RED, which is the point).
- **C3. New red R-FORK-IS-COPY.** At episode start the fork's structure fingerprint equals the live pool's. Planted: a
  fork built from the seed (not copied) after one join on the live pool; its fingerprint differs and the red fires.
- **C4. Seed constraint vs G3's guard.** `GrowthLoop.__init__` and `make_admission` refuse seeds outside G3's block
  9000-9999. G9's blocks are therefore CARVED INSIDE 9000-9999, disjoint from G3's own confirmatory and pilot seeds and
  from F32's probe seeds; the guard is not changed by this file. The integrator claims the carve on the board (item 12).
  - **Dated line, 2026-12-24 (A and B agree; the old text stands).** G9's seeds are the listed seeds of 672000-735999 (every
    64th number, `g9-seed-block-PROPOSAL-1224.md`). The guard is to take this block by name; G3's default guard stays 9000-9999 for every
    other caller, and fixtures stay in 9900-9999. The keeper checks the board before any claim. R1.11's development block
    ("inside the C4 carve") takes its own eight seeds from the same list.
- **C5. Drift reads under the fork rule.** Section 3.3's probes run on a per-episode copy. Registered before data:
  drift probes run on a RESET copy (matching R1.2's posed rule), so drift reads the pool's structure and grown units
  across the three timepoints, not carried running state; a carried-state drift reading is out of scope for G9.
- **C6. Feed columns when N rises.** `posed_problem.py` refuses padding, while `_retire_column` adds a zero row. Rule
  named: when N rises by a join, existing feed columns gain ONE ZERO ROW per joined unit (the joined unit receives no
  feed until a later solve writes it), recorded per episode; any other reshaping (padding with non-zero values,
  truncation, transposition) is refused by name, and R-WIDTH-FOLLOWS-N's planted case checks both.
- **Gating.** Section 6 items 15-17 and 22 gate the PILOT, not only the freeze (a pilot SD from a build without them is
  not a P1 source).

### R1.10 Review fold 2b (2026-12-05; reviewer D at 1ddb96e4: CHALLENGE on three, CONFIRM on the rest)

- **D1. Grown-pool restore (with C1).** Item 22's build is: replay the join rows from the lake onto the seed pool, then
  restore the continuation. It is OWED to the threads building the D3 -> D2 part and the `join_fed_unit` live caller
  (design note draft PR 31), not built here. R-REBUILD-RECORD's planted cases include a record written by a joined pool.
- **D2. What the restart leg tests under RESET (P8 item 4, disclosed).** The reservoir has no learning rule and its
  record holds running state, not weights; a reset copy's answers depend only on the seed and the joins. So with the
  record deleted, a re-drawn pool gives the SAME answers, and red (vi) (answers not reproduced) cannot fire on that
  case. R-REBUILD-RECORD therefore reads `state()["reservoir_restore"]` (must be None) and the pool fingerprint, never
  the answers. Under RESET the fresh-process re-solve tests JOIN REPLAY (structure), not the continuation. Every G9
  scratch brain is a persisted one (`persist=True`, throwaway home): a non-persisted brain never reads the lake.
- **D3. Drift probes (with C5).** Presenting a probe advances whatever pool it reads, so section 3.3's probes read a
  per-episode copy, never the live pool; R-FORK-ISOLATION covers probe episodes as well as posed ones. Pinned before
  data: RESET copy. Consequence, declared now: on a reset copy, drift at the sleep and restart timepoints is zero by
  construction unless a join happened between them, so those cells are NOT READ when no join occurred (reported as
  "not read: no join", never as zero drift); they are read when one or more joins occurred.
- **R1.4 completed.** The readout learner is built at PD_H (`posed_problem.py`, about :103). Rule named: units past
  the learner's width (unit 257 onward at N = 256) are refused by name until the learner is rebuilt at the new N, under
  the C6 zero-row rule; no silent truncation. Three manifest ports also take the birth constant N (`engine/brain.py`
  about :7490, `grown_feed.py` :112, `interaction_learning.py` :2760); each reads N from the pool, and
  R-WIDTH-FOLLOWS-N's planted case touches all three. Owed to the same build threads as item 22 (section 6 item 16).
- **R-ONE-POOL counting.** Counting mechanism, proposed: every pool construction and every fork registers in a
  per-brain ledger by kind (`live` / `fork`), and the red reads that ledger at episode end. It covers EVERY arm; A1
  (reservoir removed) must hold ZERO live pools. No fork tag exists in code yet: the ledger is part of item 15's build.
- **Seed overlap, disclosed.** F32's probe seeds 9100-9105 sit inside G3's confirmatory block 9100-9107, marked
  "read once" (`g3-growth-loop.md` about :544). Not ruled here; G3's reviewers rule (routed by the coordinator). G9's
  carve (C4) excludes 9100-9107 in any case.
- **Copy at scale (with A2).** A full copy per episode costs the whole pool each time; at millions of units the copy
  shares weights and allocates running state only. Item 20 measures it; F32 owns the build.
- **R1.6 relabelled.** Apart from freezing at N = 256 without RIW's result (R1.8, the one owner value R1 adds), none of R1.6's flags is an owner value: the cap was answered (#6514, "Fund more runs");
  problems, budget B and the deltas are author choices (item 4); the transport form is the integrator's (item 14a).
  Per reviewer D, delta, pi0 and B define MET, so they go through the reviewers' C+D debate before the pilot. Items 15
  and 17 need landings on `main`, which stay Luan's asks.

### R1.11 Debated values (2026-12-05; reviewers C and D, three rounds, sides swapped in round 2; pre-data)

Decided at reviewer level under Luan's 2026-12-05 08:39Z research-and-debate rule and reported to Luan afterwards; none
is Luan's own ruling. Fixed before the pilot and never revised from it. These fill section 6 item 4.

- **delta = 0.05** on the normalized held-out score (chance 0, bar 1), for EVERY leg: superiority, equivalence,
  non-inferiority and the damage check. Section 4.4's simulation sets the cap from the pilot SD; if it exceeds 69 seeds,
  delta stays 0.05 and the seed cost goes to Luan. Drift metrics take their own per-metric values, registered
  separately before the pilot. Losing position, recorded: 0.10 for superiority legs with 0.05 equivalence margins (its
  best case: a part buying under a tenth of the chance-to-bar span is not worth carrying to millions of units, and 0.05
  is about one SD of probe noise; against it: 0.10 vs 0.05 is the fourfold seed-cost axis, and the decided 0.05 is
  fixed before the pilot with its cost reported to Luan if the cap passes 69). Corrected 2026-12-05 (reviewer nit):
  the probe-noise point was the argument FOR 0.10, and an earlier wording listed it against.
- **pi0 = 0.5, pi1 = 0.8.** A seed is SOLVED when every registered problem except the built-unsolvable one meets its
  predicate on the TEST split within B. The cap may exceed 18.
- **B per problem** = the larger of (a) three fresh pause budgets (k_max = 3), converted ONCE and statically to ticks and
  teaching exchanges at the loop's registered schedule, and (b) twice the engine arm's largest ticks-to-solve and
  exchanges over a DEV block disjoint from pilot and campaign seeds, on the frozen grower. The dev block is claimed on
  the seed board before it runs and is never reused as pilot or campaign seeds (inside the C4 carve). B spans at least
  one sleep after the last admission; B is never wall-clock; every arm idles to B; 10x B is runnable (the P8 re-test
  axis). Losing positions: (a) alone; (b) alone.
- **4B, descriptive.** The presized arm also runs at 4B on pilot seeds. Descriptive only, no alpha spent.
- **N.** G9 freezes at the N that the reservoir input-widening result (RIW) lands. Freezing at N = 256 WITHOUT RIW's
  result stays the one owner value R1 adds (R1.8, R1.10).

### R1.12 Join timing settled (PR 31: a join happens at the first sleep review that keeps the unit)

- **A10 (sleep off) also removes joins.** With no sleep there is no review, so no join; A10's contrast is therefore
  sleep-plus-joins, and is reported under that name.
- **Drift at the growth timepoint is NOT READ.** No join exists before the first sleep, so on a RESET copy (R1.10 D3)
  drift at growth is zero by construction; reported "not read: join only at sleep", never as zero drift.
- **Same-process re-read first.** After the join, a same-process re-read on a fresh copy precedes the fresh-process
  re-solve, so a join that fails to apply in-process is separated from one that fails to replay from the lake.

### R1.13 Red wording (debated)

- **R-FORK-IS-COPY** compares `params_fingerprint` PLUS a checksum of `w_in` (encoder rows), the unit signs and N between
  the fork at episode start and the live pool. Planted: R1.9 C3's seed-built fork after one join.
- **R-ONE-POOL** (replaces R1.10's ledger proposal): collect garbage, then count live UNTAGGED pools of the base pool
  class (every pool class, subclasses included); exactly one untagged pool may exist and it must be `brain.reservoir` by
  identity (zero in A1, the reservoir-removed arm); plus a construction counter starting after boot (a weak-reference
  set filled at construction is acceptable). Forks carry their tag and are counted separately. Planted: a posed door
  that builds its own pool.

### R1.14 No wake-tick feed for grown units (reviewers C and D, confirmed 2026-12-05)

There is no every-tick feed into a grown unit. The every-tick drive (`Brain.reservoir` on the default tick) sees a grown
unit only after its join (R1.12: at the first sleep review that keeps it), and then only through its encoder row. Before
the join, and for any feed into it, posed reads use the actor-carried feed on the per-episode fork (`percept_fed` on the
copy). So no G9 contrast may claim that a grown unit shapes awake ticks before its join, and A2 ("feed neutered")
neuters the actor-carried feed on the fork, not an awake-tick feed that does not exist.

### R1.15 A3c is an encoder swap on THE reservoir (reviewer D, 2026-12-05)

G9's copy-transport neuter A3c installs a norm-matched random matrix as the reservoir's encoder, which is a swap on
`Brain.reservoir`. Under the encoder-swap rule (PR 14, `encoder-swap-joined-rows-DESIGN-DRAFT.md`: joined rows kept,
swaps journaled write-ahead in lake order, any swap on the brain's pool refused until the journal exists), A3c needs a
REPLAYABLE swap kind before the pilot, so its restart leg can restore the swapped matrix. A3c runs only on scratch-home
brains (never the live home). Added to section 6 as item 23, gating the pilot: the replayable swap kind is built, and
A3c's restart leg restores the same `input_crc`, N and fingerprint.

### R1.16 Reviewer decisions of 2026-12-05 carried into G9 (pre-data, nothing run)

- **Posed problem.** The canonical growth adapter accepts c1d (PR 23 6213f824: allow-list ii.xor, ii.twin, c1d;
  i.S0C1 stays refused). ii.twin never licenses growth and ii.xor's witness is not expressible, so c1d is the only
  problem the posed path can grow a solution for. G9 names its posed problem in its own dated pre-data line at freeze.
  Owed before G9 leans on the posed path: a stack-on positive control there (the join pilot's attempt 4 on c1d is that
  read if it lands; G9 cites it, or runs its own).
- **Taught guard 2 voids a seed.** One-grower T6c piece A (PR 23 e8e4abd2) refuses every further taught pose on a home
  holding a `taught_refusal` row with `rolled_back` false. A G9 seed whose home reaches that state is VOID (recorded,
  not scored, not replaced silently); the record lists each voided seed.
- **G3 budget multiplier.** The rule is in the frozen G3 plan (amendment (h), 16dc193a); its value is unset until G2's
  repair and the O1 contest. G9's budget B waits on it (section 6 item 4).

### R1.17 One-turn posed problems make the reservoir's recurrence invisible (reviewers C and D, 2026-12-05; pre-data)

**Fact (C and D read the episode construction, the reset and per-turn call, and the config; the fixture below is the reporting thread's, not re-run by them).** Every pinned one-turn posed problem (c1d, ac1d, ii.xor, ii.twin;
`taught_problems._episode` builds a combo episode as ONE probe turn) resets the fork's carriers and calls
`pool_features` once per turn (`readout/posed_problem.py` about :684-705); the pool config is TUNED with T_in = 1 and
every pool synapse has delay 1. The pool runs one tick from rest and no recurrent synapse delivers before the read.
On those problems the reservoir is a fixed random threshold layer over the encoder. Fixture: 0 of 8,192 born feature
cells changed across 12 join configurations; a two-turn sequence without reset shows changes. The i.* and U families
are three turns.

**What changes in G9.**
- **R1's "RESET means ... test the pool's STRUCTURE" is narrowed:** on a one-turn problem the readable structure is the
  input map only (encoder rows, thresholds, and a joined unit's own encoder row as a new feature cell). Recurrent wiring
  is NOT readable there.
- **Structural-null legs.** Any arm or leg whose difference from A0 lies only in the reservoir's recurrent wiring is a
  structural null on one-turn problems: A8 (rule-grown vs imposed vs random wiring) where the wiring is inside the pool,
  A6/A7 where grown units differ only in their recurrent attachment, and section 3.3's drift reads of pool structure.
  Since R1.16 leaves c1d (one turn) as the only growable posed problem, each such leg either (a) moves to a three-turn
  family (i.* or U), named in its own dated pre-data line, or (b) is declared NOT READ on c1d in that line. Silence is
  not allowed: an unlined leg on c1d VOIDs that contrast. A1 (reservoir removed) and A2 (feed neutered) change the
  one-tick input map and stay readable on c1d.
- **New red R-RECURRENT-VISIBLE** (added to 3.4): before a leg reads recurrent structure on a problem, a planted
  recurrent-only change (one join, wiring only) must move at least one feature cell on that problem's episode. Planted
  case for its red: the same change on a one-turn c1d episode must move none (the fixture's 0 of 8,192).

### R1.18 Widening the rank-coded learner needs a stated law (reviewers C and D, 2026-12-05; pre-data)

On this learner (rank code through exp(-(t_post - rank)/8), t_post = input count), adding an input either rescales
every existing drive by exp(-1/8) = 0.8825 per silent added unit, or leaves the new input unreadable. G9 does not pick
the form; the row that owns the learner's widening states it as a law before G9's freeze (section 6 item 21), with
reds for both consequences: (i) the rescale form must leave every prior input's drive ratio unchanged and its absolute
drive at 0.8825^k after k silent added units; (ii) the unreadable form must show the new input moves no output.
Widening grows each neuron's synapse count together with its weight, eligibility and spike-time lists; red: after
widening, every one of those per-neuron lists has the new length, and a planted widening that skips one list is
refused.

Added to section 6: **24.** every structural-null leg of R1.17 has its dated pre-data line (moved or NOT READ);
R-RECURRENT-VISIBLE counted on its planted cases. **21.** the learner-widening law of R1.18 stated by its owning row,
with its reds.

### R1.19 Folds on R1.17/R1.18 (reviewers C and D, 2026-12-05; pre-data)

- **What a NOT READ leg does to the verdict.** A NOT READ leg is neither met nor unmet. G9's claim sentence names every
  leg not read and why. G9 cannot read MET on a set of legs that leaves out every recurrence leg unless the claim says
  so in words. Draft claim sentence for that case, written for a non-specialist: *"The engine solved the posed problem
  better than every control that was read. The test could not check whether the reservoir's internal wiring helped,
  because the problem it was tested on gives that wiring no time to act; those parts ([legs]) were not read."*
- **R-RECURRENT-VISIBLE, tightened (replaces R1.17's wording).** The planted wiring-only change must move at least one
  feature cell of a unit that existed BEFORE the join (born cells only; the joined unit's own new cell does not count),
  and it must move it at the PROBE turn: in the posed read `features` is overwritten each turn and
  `learner.respond(features)` runs after the loop, so the learner sees the probe turn only. The planted null case (one
  turn, c1d) must move none of those born cells. On a three-turn episode this leaves two ticks for charge to arrive:
  visible but shallow, disclosed beside any reading.
- **Three-turn families are VOID until the red passes there.** A leg moved to i.* or U is VOID until
  R-RECURRENT-VISIBLE has passed on that family: no one has yet confirmed in code that context turns step the pool and
  that state carries across turns.
- **R1.18 reworded.** The fixture tried three rules, not two; under the third (time base held at 256) the new input is
  unreadable and still shifts the silent tail when it fires (up to 12 of 32 answers). So: every form tried so far has
  a side effect. The owning row states its law and a red for each consequence it has, including "prior answers
  unchanged at widening" for any form that claims neutrality. R1.18's two-form text is superseded by this line.

### R1.20 Growth legs cannot move to a three-turn family today (reviewers C and D, dated 2026-12-05, pre-data)

R1.17's remedy (move a structural-null leg to i.* or U) does not reach legs that need grown units (A6, A7, and A8
where its wiring is inside the pool). i.S0C1 with history reads STATE; the posed read uses the probe turn's features
only; the unit source trains on probe ranks. So a grown unit cannot see context turns and no growth can serve a
three-turn problem. **Until a unit source that reads history exists (or a two-turn c1d variant is adopted; in
debate), A6, A7 and A8's in-pool wiring leg are NOT READ**, and R1.19's claim sentence names them with this reason.
This line does not change A1, A2, A3c/A3a, A4 or A5.

### R1.21 HOLD, dated 2026-12-05: G9 waits on the posed-problem readout row (reviewers C and D, reversible)

Finding (PR 33 `claude/project-thread-mk8trc` at cd4a1ec5, `docs/handoff/phase-b/widening/RESULT-1205.md`): the
rank-coded learner that reads the reservoir for posed problems gets binary features, so its rank code is almost all
ties broken by index. 12-13 lines carry 95% of the drive after teaching at 256, 1,024 and 2,048 inputs alike (the
highest-index silent units); zeroing weights outside the last 32 ranks changes 0-3 answers of 200. A wider pool cannot
help this readout as configured.
- **G9 does not freeze and spends no confirmatory seed** until the new readout-encoding row ("Redesign how posed
  problems read the reservoir") decides. Its decision reaches G9 only through a dated amendment of these pins (R1.1-R1.20,
  especially R1.4's width rule, R1.17-R1.19's recurrence legs and R1.18's widening law).
- **The c1d population dev check (seeds 9960, 9961) still runs**, and its record carries: *"a problem may be unsolved
  because of the read window, so units grown to fix it may be fixing the reader."*

### R1.22 Recurrence census ruling, dated 2026-12-05 (reviewers C and D; doc only, nothing run)

Finding (PR 31 at 063b6f3e, posed code 9ae29fd4, seeds 100-107, read by C and D): the reservoir's recurrent wiring
cannot affect any one-turn posed problem as built. ii.xor, ii.twin, aii, c1d and ac1d are BLIND on 8 of 8 seeds,
because the read is the first tick after a reset. On the three-turn problems (i.*, U, U_S) recurrence reaches the read
lines; whether it changes their answers is NOT YET MEASURED, since no learner solved them.
- **A reservoir-crediting arm counts only on a problem labelled REACHES ANSWERS.** So G9 needs at least one multi-turn
  problem with that label before any reservoir-crediting arm can be read.
- **Any leg that needs recurrence or a join to change a one-turn posed answer is NOT YET REACHABLE** and says so in
  the claim sentence (R1.19), beside the legs already NOT READ under R1.20.
- **Second dependency:** the T131 contest showed part of the "needs growth" diagnosis on c1d and i.S0C1 may come from
  the old reader's 13-line window. The c1d eligibility screen is rerun under whichever reader R1.21's readout row
  adopts, and the 9960/9961 dev check record carries R1.21's read-window caveat until then.

**R1.22 folds (reviewers C and D confirmed 0e44ac9b, dated 2026-12-05; doc only):**
1. **"Reservoir-crediting arm" means an arm whose contrast is the recurrent wiring, a join or leave, or carried
   state.** An arm that removes or swaps the whole pool still changes one-turn answers, because on the first tick the
   pool is a feed-forward projection. Such an arm stays readable on one-turn problems, but its claim sentence credits
   the projection, not the recurrence.
2. **NOT YET REACHABLE is a structural not-read.** It carries no null record and deletes nothing (P8's deletion after a
   null result does not apply). It re-opens when the read-length row lands or when the three-turn answers are re-read with a
   solved learner.
3. **The BLIND / REACHES labels are bound to the posed reader at 9ae29fd4 and to one-tick reset reads.** Any change to
   the reader, the read length or the carry reopens them. The pinning red is PR 31's
   `test_held_by_structure_is_pinned_to_one_turn_one_tick_reset_reads`.
4. **NOT YET REACHABLE covers reservoir and join legs only.** A leg where a grown unit reaches the owner through its
   feed or return port is outside this census and keeps its own status under R1.20.

### R1.23 Lifting amendment, dated 2026-12-14 (DRAFT, pre-data, UNCERTIFIED; owes reviewers C and D)

The lifting amendment for R1.21, R1.22, the T117a line (section 6 item 1, R1.1, R1.6), joins-off pilots, the
retention endpoint (E-RET), the 2026-12-14 tie rule (presized twin = A5 / leg L2; cost leg C-COST) and decision 2 is
`LIFTING-AMENDMENT-1214.md` in this folder. Until C and D confirm it, every line above stands as written.

### R1.24 A8 is NOT TESTED on G9's signed growth source, dated 2026-12-28 (pre-data; confirmed by reviewers A and B, 2026-12-28)

1. **Status.** A8 can't be read until G9's growth source gives units that a link can reach. It is held as R1.20 holds A7:
   the campaign reports "wiring between grown units: not tested", never "makes no difference", and G-R9 (vii) stays not
   tested.
2. **Why.** A `column.v1` unit (S1's source) first fires at the last step of its window. Measured on fixture seed 9900: on
   c1d all 135 windows are 4 and all 801 first spikes fall on the last step; on ii.twin all windows are 3 and all 270 do. An
   arrival adds nothing in the step it lands, so no link acts inside another unit's window, and the imposed, random and
   rule-drawn wirings give the same answers. M1 has not been measured.
3. **What reopens it.** Before any A8 seed: the share of units with at least one taught text on which another unit fires at
   least one step before the unit's own first spike, or before its window ends when it is silent
   (`g9_wiring_freeze.reachable`). It is an upper bound: it takes any other unit as a possible source and leaves out the
   link's delay, and a share above 0 doesn't show that the drawn links use it. So a share of 0 is enough to say "not run".
   The smallest useful share, and the power check, are counted on the links each arm really draws that
   can act, with their delays; the share is proposed from practice on spent seeds and signed by A and B.
4. **When it is counted.** On one spent seed when M1 is registered, and again for each new growth source, `column.v2`
   included.
5. **The arms.** A8-imp, A8-rand and the drawn reference A8-rule are built and off (`g9_wiring_freeze.WIRING` is None).
   A8-rule is drawn by our code from the measured distance rule, never grown; it decides nothing and never stands in for A0.
   Owner: the thread that built them ("Build G9's wiring and freeze controls"). With no growth source with reachable units,
   or no placement rule by what a unit listens to (point 6), planned by 2027-02-28, they are deleted, and the row still says
   "not tested" (reworded 2026-12-28, signed by A and B). Attachment of units to the pool is a different question, near A2,
   and would need its own row and name.
   - **Decided 2027-01-02** (A 08:03Z, B 08:02Z): G4's T2 and Part D are closed as "not answerable on this engine", because no
     placement rule has a use of its own, and that decides A8 with them. The three arms are removed in the first batch after
     33, at the latest 2027-03-31; nothing may start to use them before. Main f9fccb6de holds them, should a growth source
     with reachable units and such a rule ever exist. The row stays "not tested", never "no difference", and the question to
     Luan before the freeze (R1.26, point 6) names it.
6. **Places on the sheet say nothing about what a unit hears** (added 2026-12-28, signed by A and B that day; put in here
   2027-01-01). The two coordinates that a link's distance uses come from the seed and the unit's number alone; depth and
   layer do follow its sign (`g9_wiring_freeze._plan`, `placement.place_labeled`). On seed 9900 the 135 places are the same
   whatever the units' signs and whichever the problem. So a link drawn by distance is no likelier than a random one to join
   units that are useful together, and imposed columns group units that have nothing in common but their place. Even with
   reachable units, A8-rule or A8-imp against A8-rand could show only what the shape of the wiring does (link length and so
   delay, clustering), never that the measured distance rule, or columns, put the right units together. Reachable units
   alone therefore don't reopen A8. It also needs:
   - a signed placement rule that places a unit by what it listens to, never by the problem's name, has a use of its own, and
     is fixed before any wiring is drawn under it (T2's design as signed, section 7);
   - a rival arm that links straight by what units listen to, without a place. Otherwise a win of the distance rule would
     show only that the places repeat what the listening already says;
   - the overlap of the rule and the random law, printed (`overlap`). On today's sheet, about 60 um across, they share about
     87% of their mass. A and B sign the largest overlap at which A8 may run, together with point 3's smallest useful share.

   Until then the row says "not tested" for both reasons. A question about the shape of the wiring alone isn't A8 and would
   need a name of its own.

### R1.25 Arms A2, A6, A9 and A0-shuf as built, dated 2026-12-28 (pre-data; ruled by reviewers A, B, C and D the same day)

Built in `src/snn_data_lake/instruments/g9_feed_controls.py` (PR 229). No counted seed has been read. A rehearsal on the
exposed fixture seed 9900 (c1d, one epoch per attempt) prompted point 4. Every line above stands except where a point here
names it.

1. **A2 is report-only, and N0R takes its place in G-R9 (ii)** (section 3.1, "A0 > A2"). A2's units are random ones that
   each fire on as many taught texts as A0's unit at the same ordinal, on A0's own feed columns, so their drive norms are
   equal unit by unit. `g3-growth-loop.md` (d3) makes the zero feed the deciding cut. A0 > N0R is the same test as in
   G-R9 (i): it is counted once, and no leg or alpha is added. A2 needs no damage check. In section 4.1b leg L5
   (A0 > A2) leaves the testing order; the other legs keep their order and their alpha, and K is one lower (7 where 4.1b
   says 8, by this point alone).
2. **A2 and A6 take one number from A0's search**: the firing count per unit, and the words per batch. A tie with A0 names
   this as a possible reason. If A0 keeps every word in more than half of its batches (`every_word_batches`), a missing
   A0 > A6 is INCONCLUSIVE for "the search matters".
3. **A0-shuf permutes the reader's weights only**, each label neuron separately, over the input lines that a taught text
   uses, by one named draw per seed. The grown units' input weights are fixed at birth, so the reader is the only trained
   projection. A9 and A0-shuf are read from A0's own saved brain and are never taught.
4. **A9 and A0-shuf are decided on answers limited to the labels of the taught texts** (`taught_score`). In the rehearsal
   A0 answered 48 of 48 and A9 none, because an untrained reader answers with labels the problem never teaches; limited to
   the two taught labels A9 had 28.
   - Only the pick of the answer is limited. No weight, spike or lesson changes.
   - A tied or silent read counts as a guess, 1 over the number of taught labels.
   - The unlimited score is reported. A0 and every taught arm keep the full label set.
   - For the damage check every neuter arm's limited score is reported too. If the two scales give different damage
     verdicts, it goes to reviewers A and B before anything is called.
5. **Owed before the freeze**: the power check of every line that uses A9 or A0-shuf, again, on spent seeds, with the SDs
   of the limited score from the pilot. The SD is taken from the seeds and never replaced by a binomial: c1d's 48 taught
   texts fall into four cells, and an untaught reader tends to answer a whole cell alike, so these scores may move in
   steps of about 12. If delta or the seed count changes because of it, it goes to reviewers A and B before the freeze.

### R1.26 Legs that can't be read leave the testing order, dated 2026-12-28 (pre-data; SIGNED by reviewers A and B at 0dcdbb710)

1. **The rule (section 4.1b).** A leg declared NOT READ by a dated line written before any data, for a structural reason,
   leaves the testing order before the freeze. The other legs keep their order and their full alpha. This never applies
   after a seed is read, nor to a leg that failed or went VOID.
2. **Out:**
   - L5 (A0 > A2), by R1.25 (PR 229): the feed is tested by A0 > N0R instead.
   - L6 (A0 > A4). On the signed pose the one return row listens for EXPLORE, which no problem teaches, so no answer reaches
     a unit and A4 can't differ from A0 (measured on fixture seed 9900, c1d). No return row is added: on a one-turn problem a
     return reaches only the next, unrelated lesson, and a judged read clears it first. L6 comes back with a problem where an
     earlier answer matters to a later judged one.
   - L7 (A0 against A8-imp), while A8 is held (R1.24).
3. **Left:** L1, L2, L3, L4, L8, in that order, so K = 5 legs. L2 (need) is two contrasts that must both pass, A0 > N0 and
   A0 > N0R, so p* is worked out from six: .8^(1/6) = .9635. The strictest leg (transport, at .0151982) then has the
   multiplier 15.66 where nine contrasts gave 17.09. n0, the seed cap and the section 4.4 simulation are worked out again
   from these before the freeze.
4. **L1, L2 and L8 can't leave this way.** G9 can't freeze until transport is readable. The text door for that is built only
   after G9's screen.
5. **No credit for an unread part.** The claim sentence names each one and why, and never says "makes no difference".
6. **The verdict.** Before the freeze the coordinator puts one question to Luan: may MET be claimed with the return path and
   the wiring between grown units named as not tested? Until Luan says yes, a campaign in which every tested leg crosses
   reads TESTED LEGS PASSED, which is not MET, and T117 stays open. If Luan says yes, it reads MET, and the sentence names
   both untested parts in plain words.

### R1.27 L6 comes back, read on `say.back` alone, dated 2027-01-02 (pre-data; SIGNED by reviewers A and B, with their changes in)

R1.26 point 2 took L6 out until there is a problem where an earlier answer matters to a later judged one. `say.back` is that
problem (`/mnt/project-files/g9/return-problem-1228/DESIGN-1228-r4.md`, signed by A and B). Practice on used seeds prompted
this line; no counted seed has been read.

1. **What practice showed** (2027-01-02, commit ca4953095, rows in `/mnt/project-files/g9/say-back-run-0102/`). A0 had 8 of 8
   pairs right on all four used seeds (9528 to 9531), read in a fresh process; its rule asked for 7 or 8 on three of four. On
   fixture seed 9900 A0 had 8, A4 4 and A4-shuf 4. The controls were not run on the four seeds. Practice, never evidence.
2. **L6 is read on `say.back` alone, in a brain that holds no other problem.** It is two contrasts that must both pass:
   A0 > A4-shuf, which decides, and A0 > A4 beside it. A4 and A4-shuf can get at most 4 of 8 by construction, so a control
   above 4 voids the leg. Learned means 7 or 8 of 8. This A0 has its own return rows (GREET and GOAL in turn, weight 1.0,
   delay 0), so it is never compared with the A0 of another leg, and no result here is said of the EXPLORE row.
3. **Order and sizes.** The order is L1, L2, L3, L4, L6, L8, so K = 6 legs. L2 and L6 are two contrasts each, so p* is worked
   out from eight: .8^(1/8) = .9725. The strictest leg (transport, at .0151982) then has the multiplier 16.68 where R1.26
   had 15.66. n0, the seed cap and the section 4.4 simulation are worked out from these before the freeze. L6 adds three
   brains per seed, about 0.24 core-hours. **For the freeze:** L6's SD may be 0, so it isn't sized by the SD. A and B suggest
   an exact sign test over the seeds at .0303964 for each contrast, which needs at least six seeds that all agree. The
   smallest effect that counts is named before the pilot; 3 pairs is what "learned" means here (7 against 4).
4. **The price of its place.** L6 stands before transport. If L6 is missed or void, L8 is NOT TESTED (section 4.1b). So one
   control above 4 on one seed closes transport as well.
5. **If L6 is missed.** Both controls are capped, so a miss can only come from A0, and it can't tell "not learned" from "the
   return is useless". L6 counts as NOT CROSSED and carries no verdict and no NULL-RECORD, nothing is deleted, and L8 is NOT
   TESTED. The campaign reads INCONCLUSIVE, as with a VOID leg in section 4.1b, unless a powered failure came before. The
   words are "this problem was not learned", never "the return makes no difference". L6 can't leave the order afterwards
   (R1.26 point 1).
   - A0 counts as not learned when under three quarters of the seeds have 7 or 8 of 8. The freeze may set another share,
     before any counted seed.
   - A seed that A0 doesn't learn stays in both contrasts with its score. It is never dropped or replaced.
6. **`say.back` enters nothing else:** not G-a, L1 to L4, L8, the damage checks or another problem's score.
7. **The claim, if L6 crosses:** in this problem the grown units used the brain's own last answer. Both controls are at most 4
   by construction, so the two contrasts say one thing, that A0 got above half, and aren't two independent findings. The claim
   names the limits: eight pairs, all taught; words chosen so that growth can find them; each pair begins from a reset; taught
   with the taught answer coming back and judged with the brain's own. It doesn't say that the return helps chat or other
   problems, nor that the return weights learned (none moved in practice).
8. **The question of R1.26 point 6 to Luan** then names only the wiring between grown units as not tested. It says in the same
   breath: the return path was tested on one small problem made for it, with stronger rows; in the other problems the return
   row carried nothing. The MET sentence says the same.
