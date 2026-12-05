# E3 PREREG: growth-loop machinery on SHD (route (a), D-293) -- g5-integrator, 2026-11-05 ~23:20; TEXT BEFORE CODE OR DATA (D-239)

Owner (D-293, verbatim pick): "(a) Harness now, (b) engine later (Recommended)". Row: "Test SNDL real engine loop on the
SHD dataset". Scope label, binding on every slide and record: **"growth-loop machinery on SHD"**, NEVER "the engine",
always with its caveat beside it: **"input = per-channel spike totals; the learner's rank code has no time axis"**.
NOT claimed: the canonical engine adapter (refuses: G9_A_UNREADY, growth_loop.py:937-953); any protect step for old
tasks (none exists: only a grown unit's w_in freezes, grown_code.py:58); the posed-problem text contract. Route (b)
(the G9 pieces in src) is a separate later row. Step-1 map: E3-ENGINE-ROUTE-STEP1.md (#8278).
Blocker status: issue 03 says "Blocked by: 02". D-293 ordered this DRAFT; RUNS wait on the orchestrator's ruling on
E1/E2 (E1's LIGHTRUNs have priority). This text does not lift the blocker.

## 1. What runs (src at int3 265b8193 == origin/main 847706a7 for every file used; harness OUTSIDE src)

- Loop: `growth.growth_loop.GrowthLoop(learner, problem_id, ledger, source, batch=4, gated=True, gate, epochs,
  a_max=3, n_codes=30, admission, resolve_problem)` -- the generic grow -> attempt -> pause loop, unchanged.
  `n_codes` = 30 = the task's distinct train recordings; budget first = 32 >= 30 clears open_problem's check
  (growth_loop.py:228). Ledger = `Ledger(<tmp dir>/lake.bin, BudgetValues(first=32, beta, k_max))` in a throwaway dir
  (the Ledger refuses the live home, :106-121). No Brain, no NORD_HOME, no lake write.
- Admission: `make_admission(site, centre_um, density_per_mm2, seed=9300)`; it has no defaults by design (G4/G7
  campaign values). site/centre/density are INHERITED from growth_loop's self-check fixture (:1077-1079), disclosed:
  placement/labels are bookkeeping for the gate here and play no role in SHD scoring.
- Learner core: `readout.interaction_learning.SpikingInteractionLearner(responses=<the 10 English digit labels>,
  n_in=700, seed, tau, t_post)`. ONE learner carries all five tasks; every GrownUnit.out has 10 synapses.
  `_require_effect_boundary` is a no-op without an event_sink (:714-716), so harness deposits are legal.
- Teaching rule per train sample (the core's public respond/learn_turn are text-only, so the harness drives the
  R-STDP primitive directly): predict = argmax of (core drive + grown drive) restricted to the task's two classes;
  `_deposit(true, code, +1)`; on a miss also `_deposit(predicted, code, -1)`. Frozen-core arms skip the core deposits
  (only grown out synapses learn). Grown out learning = the restated chat_grown_deposit (below) with the same sign.
- Grown segment: `growth.grown_code.GrownUnit` with w_in of length 700 (grown_code is width-generic: `_drive` zips
  w_in with the ranks, :73-78); admission ONLY through `grown_code.admit_rows` inside the loop.
- Grown read + learn: src reads grown units into the label drives and learns their out synapses in
  `posed_problem.chat_grown_drives` / `chat_grown_deposit` (:946-982), but `_chat_context` pins n_in == 52 and the
  52-intent responses (:899-905), so it refuses SHD. The harness RE-STATES those two functions over the SAME src
  primitives (`segment_psp`, `latency`, `clip_to_sign`, `r_stdp.accumulate_causal`, `r_stdp.reward_deltas`); no new
  rule (P2). E0 proves the restatement byte-equal to src (section 5).
- Input vector per recording: the 700 per-channel event totals (np.bincount of `units`, minlength 700). This equals
  stretch_frame summed over bins; computed directly. Disclosed: the rank code has no time axis, so timing is lost.
- Rank-code ties: `rank_code` sorts stably, so equal counts (every silent channel) are ranked by channel index
  (rank_order_coding.py:23-29). t_post below keeps silent channels out of every read.

## 1b. Timing constants (P1: from a measured quantity, fixed before any training)

On the fit set's train recordings (all five tasks): A = the 10th percentile, over recordings, of the number of channels
with count > 0. Then t_post = A (every channel ranked >= A contributes PSP(t_post - rank) = 0, so silent/tied channels
never enter a read in >= 90% of recordings); tau = A / 4; unit window = A; grown read time t_post_g = A + 1 (mirrors
src's `t_post_g > max window`, posed_problem.py:336). A, t_post, tau are computed at prep, printed, and posted before
the pilot.

## 2. Data, tasks, splits (official TEST file never opened)

- Recordings: E1's frozen ids only: fit_ids.npy (400 recs, 20/class, speakers {0..3,6..9}, sha 3eaece18...) and
  probe_ids.npy (200 recs, 10/class, speakers {10,11}, sha 4040ff31...); both sha-asserted at load.
- Tasks: T1 {0,1}, T2 {2,3}, T3 {4,5}, T4 {6,7}, T5 {8,9} (English digits).
- Per task: train = 15 fit recs/class (30), val = the other 5/class (10), drawn once by default_rng(9310) per class from
  ascending ids; probe = that task's 20 probe recs, read only at the scoring points of section 4.
- Orders: O1 = T1..T5, O2 = T5..T1, O3 = a default_rng(9311) permutation printed at prep.

## 3. Arms (one source commit; each differs from G+ in ONE setting)

| arm | growth | start segment | core |
|---|---|---|---|
| G+p | on (gated=True; diagnose() returns "CAPACITY" while unsolved) | empty | plastic |
| G0p | off (gate.should_grow_problem returns False) | empty | plastic |
| Pp  | off | G+p's final segment (same seed, same order), restored before task 1 | plastic |
| G+f / Pf | as above | as above | frozen core |
| G0f = the NO-LEARNING-CORE FLOOR | off | empty | frozen (nothing learns) |

- P's restore path: replay G+'s journaled unit rows through `grown_code.apply_unit_row` before task 1 (its documented
  "moves the segment one journal step" job; admit_rows is ticketed and P never enters the loop). P's out synapses are
  zeroed on restore (P learns them itself). Disclosed: P's units, and their thresholds, were calibrated inside G+ on
  later tasks' train data -- the standard pre-sized twin; P sees no probe data.
- Unit source (harness, seeded): w_in ~ N(0, 1) x 700 from default_rng(seed * 100000 + unit_id); sign +1 for every
  unit (E only, disclosed); out = 10 zeros; window = A; threshold = the median, over the CURRENT task's train
  recordings, of max over t in 1..A of the unit's `_drive` (so the unit fires on about half of them: data-calibrated).
  Batch = 4 units per growth step.
- "Solved" = the loop's own definition: every val recording of the task answered correctly (task-restricted argmax).
  attempt(epochs) = `epochs` passes over the task's 30 train recs, then returns solved. epochs = 20 per attempt.
- A task the budget does not solve pauses UNSOLVED; the sequence MOVES ON (recorded, never retried in this row).

## 4. Endpoints

PRIMARY: final OLD-task accuracy = after the LAST task of an order, the pooled probe accuracy over the four earlier
tasks (80 recs), task-incremental (argmax restricted to each task's two classes), learning OFF during reads.
Growth is credited ONLY if G+ beats P on it (issue 03). Unit of analysis = one seed's mean over the 3 orders.
Secondary (reported, never tested): per-task probe accuracy right after learning; the full accuracy matrix;
class-incremental accuracy over classes seen; units admitted; Ledger candidate evaluations (P and G0 are charged G+'s
count, side by side); wall time per arm; the count of tasks left UNSOLVED (paused at budget) per arm, order and seed.

## 5. Reds and controls (P8)

- E0 EQUIVALENCE (before any SHD data, synthetic): (i) 52-wide learner with responses = _IXN_INTENTS and a valid
  `_g9_context`: harness grown drives and deposits == src chat_grown_drives / chat_grown_deposit byte-for-byte on 20
  seeded random codes x unit sets; an out-index-off-by-one mutant must differ. (ii) 700-wide: a planted unit's
  `latency` on a planted code equals a hand computation (the width-generic claim's own red).
- NON-VACUITY (D-293), a READ-TIME neuter: training unchanged; at each primary read, every grown unit is silenced
  (`GrownUnit.silenced`) and the cell re-scored. The neuter asserts, per read, that the number of silenced units equals
  the number admitted, that every one has len(w_in) == 700 and active == False (#8288 minor: the neuter touches the
  700-wide units the read uses). Test: paired one-sided G+ > G+neutered on the primary, same seeds, same sequential
  rule as section 6. Not significant -> the growth arm is VACUOUS and G+ vs P is not credited.
- LABEL-SHUFFLE twins (#8288 (a): a random within-task permutation keeps ~40-60% of labels correct, so it still carries
  signal; the twins use a CONSTRUCTED 50% agreement instead). Per task, per class, the 15 train recs are split by
  default_rng(9312) into 8 that keep their true label and 7 that get the other class's label, alternating which class
  keeps 8 across tasks, so over a task exactly 15 of 30 labels are true and each training label is independent of the
  true class within 1 recording. Twin count: 5 (one per learning arm G+p, G0p, Pp, G+f, Pf), on O1, at every seed of
  the confirmatory read.
- NO-LEARNING FLOOR: G0f (nothing learns), O1, every seed.
- Bands (#8288 (b): per-seed 95% bands over up to 6 arms x 24 seeds false-VOID ~1 in 20): each of the 6 checks
  (5 twins + floor) is ONE pooled band per arm over all its seeds: pooled n = 80 x S probe reads (S = seeds run);
  two-sided, Bonferroni over the 6 checks (alpha .05/6, .05/12 per tail -> z = 2.638): band 50% +/- 2.638
  sqrt(.25 / (80 S)) (S = 4: +/- 7.4 points; S = 24: +/- 3.0). Outside -> that arm is VOID (twin: a leak; floor: the instrument). Disclosed: the
  80 reads of one seed share one learner, so the binomial width is a lower bound; a VOID is still a VOID.

## 6. Statistics (P1 amendment: seeds by measured SD, sequential)

- Pilot (never reused): seeds 9350-9353, arms G+p and Pp, all 3 orders -> SD of the paired difference d = G+ - P on
  the primary. n by power for delta = 5 points (one-sided alpha .05, power .8, paired), plug-in SD disclosed.
- Confirmatory seeds from 9400 up (disjoint from the pilot). Two looks at n/2 and n, O'Brien-Fleming alpha spending
  (one-sided total .05); futility stop if conditional power at look 1 < 0.1; hard cap 24 seeds. Paired one-sided
  G+ > P per core (plastic, frozen), Holm over the 2. G+ vs G0 and frozen vs plastic: estimates with 95% CIs only.
- Verdict per core: CREDITED (G+ > P significant AND non-vacuity significant), NOT CREDITED (with the CI), VACUOUS,
  or VOID (E0 failed, a shuffle twin or the floor outside its band, a sha mismatch, a run error).

## 7. Run hygiene

- Arms bigger than a light run run through g5-integrator under HEAVY-RUN.lock with the standard gate (commit < 70%,
  nonpaged < 2.05 GiB, WSL down by Get-Process, no GATE-LIVE, no open LIGHTRUN); E1's LIGHTRUNs go first. The pilot's
  measured wall time decides the confirmatory run's class before it is scheduled.
- Outputs under lanes\tickets\SHOWCASE-EXP\e3\out\ (outside the repo), sha-recorded; tmp Ledger dirs deleted after
  their rows are copied into the result json.

## 8. Raising-ambition pass

- Axis: what the growth LOOP machinery buys on a real spiking audio task against a pre-sized twin.
- Rung below: G+ alone with an accuracy curve. Ruled out: no control that is not the method (P8).
- PICKED: G+/G0/P x frozen/plastic, read-time non-vacuity test, E0 equivalence, shuffle twins, floor, sequential test.
- Rung above: the canonical engine (protect, G6 mask, retention select) on SHD = route (b); ruled out by D-293 and by
  src's G9_A_UNREADY refusal.
- Outside judge: the shuffle twins and the floor (blind to growth) and E0's src reference functions.

## 9. Files (written after this text is GO'd; shas go into the code GO)

- e3_harness.py: data load (E1 ids, bincount vectors), timing constants (1b), SHDAdapter
  (diagnose/segment/admit/attempt/score), unit source, grown read/deposit restatement, P restore, arms, reads.
- e3_selfcheck.py: E0 (i)+(ii) + mutant; src `_chat_context` refuses a 700-wide learner (why the restatement exists);
  a tiny synthetic 2-class task where G+ grows; the neuter changes a read; a shuffled twin lands in band.
- e3_stats.py: pilot SD, n by power, OBF looks, verdicts.
Unchanged inputs: shd_frames.py (sha at run), fit_ids/probe_ids (shas above), int3 265b8193.


## Amendment A1 (2026-11-05 ~23:15, g5-integrator; after GO #8291, BEFORE any code ran on data and before the pilot; D-239)
A1.1 (G0/P mechanism; found reading growth_loop.py:599-622 for the harness). The GO'd text gives G0 "a gate whose
    should_grow_problem returns False". With gated=True that makes the loop return UNSOLVED at once with ZERO attempts
    (:606-608): G0 would never train. And a non-growth diagnosis attempts exactly a_max times, then ends
    LEARNING_RULE_DEFICIT/UNRESOLVED (:612-620), while G+ makes one attempt per admitted batch (up to first/batch =
    32/4 = 8). Fix, so the arms differ in growth ONLY and train for the same number of epochs:
    - G+ (p and f): diagnose() returns "CAPACITY" while the task is unsolved (unchanged). A_G = the attempts G+ made on
      that (seed, order, task), read from its Ledger rows.
    - G0 and P (p and f): diagnose() returns "SEPARABLE" (not a GROWTH_KIND, so the loop never grows) and the loop is
      built with a_max = A_G of the G+ run with the same (seed, order, core, task); epochs per attempt = 20 as for G+.
      So each arm gets the same attempt count, hence the same epochs, as G+ on every task (a solve still stops early,
      same rule for every arm). G0/P therefore run AFTER G+ in each (seed, order, core); the gate argument is unused.
    - G0f (the floor) uses the same matched a_max with nothing learning.
    - The shuffle twins of G0 and P use the matched a_max of the shuffle twin of G+ (same seed, O1, core).
    Recorded per task: terminal state (SOLVED / UNSOLVED / LEARNING_RULE_DEFICIT / UNRESOLVED), attempts, epochs.
A1.2 (#8291 required text fix, bands). Replaces "so the binomial width is a lower bound; a VOID is still a VOID":
    the half-width of each pooled band is z x max(SE_bin, SE_seed) with SE_bin = sqrt(.25 / (80 S)) and SE_seed = the
    sample SD of the S per-seed accuracies of that arm / sqrt(S) (between-seed spread, which carries the shared-learner
    dependence); z = 2.638 unchanged. The band is computed once from the arm's own S per-seed values at the read.A2 (budget per task; found reading Ledger.open_problem :214-234). With ONE Ledger over a sequence, every problem after
    the first positive-spend one draws beta x baseline, and beta = None routes to taught_problems.budget(None, ...),
    G2's named refusal (:220-225). To keep s3's "first = 32 per task" literally, each task runs in its OWN throwaway
    Ledger, so every task's budget is first = 32 and beta is never reached (disclosed: no cross-task budget rule is
    exercised). The learner, the segment and the unit-id counter carry across tasks unchanged.

# E3 Amendment A3 DRAFT -- fair growth, seeds by measured SD, sequential (g5-builder-2, 2026-11-06, D-348)

Status: DRAFT for the orchestrator / g5-integrator (owner of PREREG-E3.md's text). DESIGN ONLY: nothing here runs, and
no E3 pilot or confirmatory data exists (e3\ has no out\ dir; only out_selfcheck.txt from e3_selfcheck.py). If adopted,
it is appended to e3\PREREG-E3.md as a dated amendment (append-only, prefix sha recorded) BEFORE the pilot runs, and
needs g5-reviewer GO + g5-reviewer-2 enforcer AGREE. It changes section 6 (statistics) only; arms (s3 + A1), endpoints
(s4), reds (s5 + A1.2) and the data/splits (s2) stand as GO'd (#8291).

## A3.0 What already answers the D-348 ask, and what does not
- "Grown vs built at the same final size from the start": already the design. P = pre-sized to G+'s final segment,
  restored before task 1 (s3); credited ONLY if G+ beats P (s4, issue 03). Same epochs per task by A1.1's matched a_max.
- "On unseen inputs": already the primary. Probe = speakers {10, 11}, never in training (s2), read with learning off.
- NOT yet P1-amendment compliant (s6 as GO'd): (a) the hard cap 24 is a habit, not "fixed target x inflation with power
  >= .8 at the cap"; (b) the futility rule "conditional power < 0.1 at look 1" can stop at a look whose mde is above the
  claimed effect, which P1 item 2 forbids; (c) no simulation guard (planted null keeps alpha, planted effect crosses
  with power) is registered; (d) two looks at n/2 and n are fixed before n is known, so look 1 can fall at n < 3.
- The deck's "~5-6 seeds per arm" is NOT an input anywhere below (ENGINE-RESUME).

## A3.1 Sample size (P1) -- replaces s6's seed rule (Holm over the two cores and the verdict words stay)
- Measured SD: from the PILOT as GO'd (seeds 9350-9353, arms G+p and Pp, all 3 orders): SD_d = sample SD of the
  per-seed paired difference d = G+ - P on the primary (mean over 3 orders). Never reused in the confirmatory set.
  Disclosed: n = 4 pilot SD is itself noisy; the design also reports power at 1.5 x SD_d (sensitivity), and the cap is
  NOT raised later if the confirmatory SD comes out larger (the reading names the shortfall, as D-343 did).
- Effect: delta = 5 points on the primary (s6 as GO'd; the smallest old-task gain E3 said would matter).
- Multiplicity: two cores (plastic, frozen) -> Holm over 2, so the design alpha for the FIRST rejected core is .025
  one-sided; the design is sized at alpha .025 (conservative for the second core's .05).
- Fixed-sample target: n0 = ceil(((z_.975 + z_.8) x SD_d / 5)^2) seeds.
- Looks: blocks of B = max(3, ceil(n0 / 3)) seeds; looks at B, 2B, ... up to the cap.
- Efficacy: Lan-DeMets O'Brien-Fleming spending of .025 (per core, before Holm) at information fraction n_k / cap,
  boundaries calibrated on 200,000 simulated NULL t-paths (same method as same64\design.py, generalized: SD, effect,
  alpha and block size become arguments; one design script, not two -- P2).
- Futility (non-binding): only at a look with mde(n_k, SD_d, alpha .025, power .8) <= 5 points that is not the cap
  look; stop there if mean(d) <= 0. Replaces "conditional power < 0.1".
- Cap: the smallest multiple of B at which simulated power at delta 5 / SD_d is >= .8 (P1 item 2).
- Simulation guard, run and posted BEFORE confirmatory seed 9400: planted null rejection rate <= .025 (+ MC tolerance),
  planted 5-point effect crosses with power >= .8, boundaries non-increasing; plus P(futility), P(cap no cross) and
  expected seeds under null / effect / 1.5 x SD_d. Fails closed.
- Seeds: confirmatory from 9400 up, in order, both arms of a seed before the next; no seed added except by the next
  block after a written look.
- Outcome words: crossed -> per s6 verdict (CREDITED needs non-vacuity too). Futility or cap without crossing -> mde at
  the seeds reached; INCONCLUSIVE unless mde <= 5 points (P8 item 4); never "growth does not help".

## A3.2 Cost note (decides LIGHTRUN vs the integrator queue BEFORE scheduling, s7 unchanged)
- One seed = 3 orders x (G+, G0, P) x 2 cores + twins/floor at the confirmatory read. The pilot's measured wall time
  per seed x the cap gives the worst case; posted with the design numbers. If a seed exceeds a LIGHTRUN (peak RSS > 4 GB
  or > ~15 min), the confirmatory set runs through g5-integrator under the lock, in parallel shards within D-316.

## A3.3 Open question for the orchestrator (not decided by this draft)
E3 as GO'd tests the growth LOOP machinery with the R-STDP rank-code learner on per-channel totals (timing lost, s1).
Today's SHD result came from the e-prop learner (h512 + delays). A growth test on the e-prop net (grow hidden units
during training vs an h_final net from the start) would bear on the result the deck shows, but there is no e-prop
grower in src; P2 / owner 10-16 ("ONE grower") would require porting growth into the one grower first, a src row.
This draft keeps route (a) as GO'd. Ruling wanted: keep (a), or open an e-prop-growth row (its own PREREG) later.

## A3.4 Ambition (self-apply)
- Rung picked: P1-compliant sequential design with a simulation guard on the GO'd fair-growth arms.
- Rung above: add an e-prop-growth arm (A3.3); ruled out here because it needs a src grower row first (P2) and an
  owner/orchestrator pick.
- Outside judge: the shuffle twins and the floor (s5), and the simulation guard's planted null.

## A3.5 Engine part (D-353)
E3 serves the engine's GROWTH step (P4d: two networks that grow to solve, inside the one lake): it asks whether growing
during learning beats being built at the final size. Engine outcome: CREDITED -> the engine keeps growing on demand
(fewer units for the same old-task retention); NOT CREDITED / INCONCLUSIVE -> the engine's growth step owes a reason to
exist beyond capacity, recorded for the G9 row. Engine-level quantity: final old-task accuracy on held-out speakers
(s4) per admitted unit.

## A3.6 g5-reviewer-4 conditions (#8614) + D-362, folded into the draft before the append (g5-builder-2, 2026-11-06)
- C1 (engine vs part). A3.5 is RESTATED: E3 is EVIDENCE ABOUT THE PART, not an engine charge (enforcer #8569 E2).
  e3_harness.py:1-4 labels itself "NOT SNDL source ... Never 'the engine'. No Brain, no NORD_HOME", and it drives the
  src GrowthLoop machinery on SHD count vectors. Its outcome words become: CREDITED -> "the GrowthLoop growth step
  beats a pre-sized twin on held-out speakers (part-level, route (a))"; never "the engine keeps growing on demand". It
  exercises GrowthLoop (growth/growth_loop.py), NOT NeurogenesisSelfImprove (the live percept grower); the owner's
  10-16 "ONE grower" merge is still open, so a credit does not transfer to the live grower. A make_brain charge arm
  is NOT added here (it needs route (b) / the grower merge; A3.3 stays the orchestrator's ruling).
- C2 (pin). Re-pinned 265b8193 -> 2f5a9c22 (D-362). `git.exe diff --stat 265b8193 2f5a9c22` = exactly
  gates/capability_bar.py + tests/test_ratified_row_gates.py; `-- src/snn_data_lake/growth src/snn_data_lake/readout
  src/snn_data_lake/plasticity` is EMPTY (re-run 2026-11-06). Every module the harness imports (e3_harness.py:31-34:
  growth.grown_code, growth.growth_loop, plasticity.r_stdp, readout.interaction_learning) is therefore unchanged.
  RUN-TIME PIN (new, needed because D9/D10 will change growth/grown_code.py on int3): the harness must import from a
  checkout whose HEAD is 2f5a9c22 (a dedicated detached worktree, or assert `git rev-parse HEAD` == 2f5a9c22 at load
  and refuse otherwise), logging the sha in every result head. Moving the pin later needs a dated line with the
  diff of the imported files shown empty, before the run it governs.
- C3 (cap algorithm, no circularity). For candidate caps N = B, 2B, 3B, ...: (i) looks at B, 2B, ..., N; (ii)
  calibrate the OBF boundaries at information fraction n_k / N on 200,000 simulated NULL t-paths; (iii) simulate power
  at delta 5 and the design SD; the FIRST N with power >= .8 is the cap. Identical to same64\design.py's loop.
- ONE SD input (D-362 / orchestrator): the design SD is the UPPER 80 % chi-square bound of the pilot's paired SD (df 3,
  4 seeds), sigma_U = SD_d x sqrt(3 / chi2_{0.20, 3}) = SD_d x 1.7276 (chi2_{0.20,3} = 1.0052; the factor is recomputed in code, not typed). That single number sizes n0,
  the looks and the cap. The 1.5 x SD_d sensitivity of A3.1 is reported beside the design (descriptive), not a second
  input. A3.1's "design also reports power at 1.5 x SD_d" is replaced by this.
