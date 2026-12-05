# D7 PREREG: leaky survival score as the sleep prune score (inside `prune_unearned`)

Row D7 (D-352, ARC7), lane g5-builder-2, worktree `lanes\b2-d7-1106` (branch `claude/b2-d7-1106`, off int3 `2f5a9c22`).
Status: PHASE 1, written before any code or data. Nothing here has been run. sha256: owed (computed by the reviewer).

## 0. Engine part and engine outcome (D-353, P4d)

1. **Engine part served:** the SLEEP PRUNE step of the grower (P4d: "after a solve, sleep prunes and saves the new
   neurons"). The live site is `Brain._sleep_tick` -> `self.grower.tick()` (engine/brain.py:3372) ->
   `NeurogenesisSelfImprove.tick` (growth/neurogenesis_engine.py:589-596, every `refit_every` sleep ticks) -> `_refit`
   (:632) -> `model.prune_unearned(x_tr, y_tr)` (:738) -> `NGSNN.prune_unearned` (growth/ng_snn.py:340) ->
   `candidate_lifecycle.heldout_prune` (growth/candidate_lifecycle.py:210) -> `select_unearned` (:188).
   Census id: P-EY (instruments/sleep_pruner_census.py:57).
2. **What the engine does better if D7 succeeds:** today a unit is judged only on the CURRENT transition buffer
   (`buffer_cap` rows), so a unit earned on a problem that is not in this buffer looks redundant and is dropped at
   the next sleep. With a survival score that remembers past refits, the engine keeps units earned on problems
   it is not currently seeing. Engine-level quantities: (a) held-out next-category accuracy on a REVISITED
   category right after the revisit begins (the grower's `_acc` slice restricted to that category), and
   (b) units the grower must regrow to re-reach its pre-departure accuracy on that category. Success = (a) higher
   and (b) lower than the incumbent, at a matched prune fraction. P4d's "Not claimed: a sleep-pruning benefit"
   stands: this is credited only at the measured scale, never as a general sleep-pruning benefit.

## 1. Existence check (P2) and what is replaced

**Instrument proven first.** Known positive: Grep `def prune_unearned` over `src` hits ng_snn.py:340 (the
brief named candidate_lifecycle.py; the method lives in ng_snn.py, its scoring rule in candidate_lifecycle.py).
`graph-exists.js` with four phrasings: "leaky survival score for pruning" -> sleep/developmental_pruning.py;
"decaying unit importance trace" -> plasticity/r_stdp.py, substrate/lake_memory.py `_Trace`; "unit activity
trace prune" -> 19 files, first sleep/lifelong_consolidation.py; "BCM trace pruning" -> no lexical match (UNKNOWN,
not absence). Each hit was read at source:

| Site | What it scores | Leaky per-unit survival score? |
|---|---|---|
| candidate_lifecycle.py:226-233 `heldout_prune._val_rmse` / `costs` | held-out RMSE with unit j removed, current buffer only | NO (one-shot, memoryless) -- THE TERM REPLACED |
| sleep/lifelong_consolidation.py:121,179-181, `learn_task` `task_decay` | P-LL: per-unit use count, decayed by `task_decay=0.15` at task boundaries; `_prune_to_budget` (:184) drops the lowest | **YES** -- a live leaky survival score (brain.py:475 `self._ll`) |
| sleep/developmental_pruning.py | DPAP port: magnitude vs random, synapse level, benchmark only (dormancy_gate.py:552 "permanent" BENCHMARK) | no (magnitude, no trace) |
| plasticity/r_stdp.py, inhibitory_stdp.py | synaptic eligibility / STDP traces | no (learning traces, not survival) |
| substrate/lake_memory.py `_Trace` | Benna-Fusi importance of memory traces | no (memories, not units) |
| sleep/sleep_replay.py:170 `downscale_prune`, sleep/structural_rewiring.py:283 `rewire` | synapse magnitude / sign-flip | no (synapse jobs) |
| ng_snn.py:331 `_solve_beta` mu | mean activity -> ridge gamma | no (regularizer, not a prune score) |

**Replaced:** the scoring term `costs[j] = _val_rmse(all minus j)` against `base` (candidate_lifecycle.py:231-233),
consumed by `select_unearned`'s `c <= base + tol` (:203). Nothing else in `prune_unearned` changes: the selection
site, the re-solve (ng_snn.py:389), `last_keep` and the placement follow-through (neurogenesis_engine.py:744-746).

**P2 disposition: MERGE, not add.** A leaky survival score already exists in P-LL. Exactly one leaky-trace
primitive survives: `candidate_lifecycle.LeakySurvival` (name provisional), used by P-EY (this row) and by
P-LL's utility (ported onto it). P-LL stays a separate PRUNER (different job: budgeted prototype units, census
P-LL); only its score bookkeeping moves. Unique capabilities ported FIRST, each with a byte-identity test before
the old code is deleted:
- from the incumbent P-EY score: the held-out discipline (`marginal_holdout` window, L1a); the
  "pays for itself" zero (tol=0, P1 derived); L3 (all-redundant keeps exactly the max-cost unit, ties -> lowest
  index, never empty); the `+inf` infeasible-removal rule and the finiteness refusal in `select_unearned`;
  `PruneResult` / `tr_idx` contract; the "too few rows -> keep everything" refusal.
- from P-LL: +1 credit on a familiar hit, 1.0 credit at birth, decay applied once per task boundary, lock-step
  reindex with prototypes/labels, `state_dict`/`load_state_dict` persistence with its finiteness refusal.
**Merge shape (P2 merge guard: no mode switch).** The primitive exposes two separate operations, `decay(lam)`
and `credit(delta)` (plus reindex/state). P-EY calls decay+credit once per refit; P-LL calls `credit(1.0)` per hit
and `decay(task_decay)` per task boundary. Two callers on their own cadences, one implementation, no `mode` flag.
Retired after the port: the memoryless `costs` path as a separate scorer (it survives only as the lambda=0
special case, tested byte-identical), and P-LL's inline `utility` arithmetic.

## 2. Mechanism

Per unit j, survival score s_j, updated once per prune call (one call per `_refit`, i.e. per `refit_every` sleep
ticks; never on the wake tick):

    c_j   = cost_j - base                      # incumbent's own held-out contribution (>0: pays for itself)
    z_j   = c_j / sigma_c                      # normalized by a running SD of contributions (P1 case (a))
    s_j  <- lambda * s_j + z_j                 # leaky trace (DPAP: reduce <- 0.999*reduce + delta)
    drop j  iff  s_j <= 0                      # DPAP's "pruned below 0"; equals the incumbent's tol=0 at lambda=0

implemented as `select_unearned(base=0.0, costs=s, tol=0.0)` (drop iff `s_j <= 0`; L3's survivor is then the
max-s unit, ties -> lowest index), so its L3 and finiteness rules apply unchanged. Survivor scores are reindexed by `keep`
(same identity contract as placement). A newborn unit starts at s=0 (its first update is its own contribution).

**Which DPAP parts are in and out.** In: the leaky accumulation and the below-zero prune rule (BrainCog
`examples/Structural_Development/DPAP/mask_model.py:140-141`). Out, disclosed: DPAP's activity term
(`unit(dendrite)*2-0.65`, read at source: `utils.py:10 unit(x) = (x - min) / (p75(x) - min)`, applied to a
per-neuron spike-count trace that `prun_main.py:93 BCM_and_trace` accumulates per epoch beside a BCM Hebbian
accumulator) is REPLACED by the incumbent's held-out contribution,
because ng_snn.py:350-353 records that activity proxies were wrong three times here; the arm that uses DPAP's
activity term is run as a pre-registered comparator (arm ACT, section 5) so this choice is measured, not asserted.
Out: the `+5` bonus on positive delta, the `exp(-floor((epoch-5)/12))` annealing (both typed constants tied to
backprop epochs), and all DPAP/BCM weight training (backprop; do-not-adopt).

**Constants and their P1 basis.**
- `lambda`: DERIVED, not typed. Memory horizon H = refits a buffer row survives = `buffer_cap` / (running EMA of
  new rows added per refit); lambda = 1 - 1/H, so a contribution's weight halves over about one buffer turnover.
  Running-baseline form (P1); recomputed each refit. If H < 1 (buffer fully replaced every refit) lambda = 0.
  P-LL keeps its own `task_decay` value through the port (byte-identity), flagged as an untouched P1 debt.
- `sigma_c`: running SD of c over all units and refits (the `_*_base` running-EMA idiom); before two refits exist,
  z = c (unnormalized; sign, hence the decision at s<=0 on the first refit, is unchanged).
- threshold 0: P1 case (a) (fixed point on a normalized, signed score) and identical to the incumbent's tol=0.
- persistence: s and the running baselines must persist with the grown model (P1 case (b) otherwise bites: a
  restart would reset history). Path found: `NeurogenesisSelfImprove.growth_state_bytes` (neurogenesis_engine.py:849)
  / `restore_growth_state` (:937); s rides that blob as a per-unit field aligned to W rows, refused on length
  mismatch. Under P4d's journaled units, s is a per-unit record field, i.e. it shares D1's prune write path (B3).

## 3. P3 runtime-use check (D-351 method)

Before the build is claimed: throwaway `NORD_HOME` scratch dir, `make_brain(seed=0)`, 800 `tick()` calls with
>= 33 nights (D-351's run shape), `.venv-lake`, live lake untouched. A sys/threading profiler counts calls into
`candidate_lifecycle.heldout_prune`, `LeakySurvival.update`, and `NGSNN.prune_unearned`, and records per call:
n_units, n_drop, lambda, H, and whether any s_j changed sign. Known positive that must be counted:
`NGSNN.fit` (same `_refit` path, one step upstream); a zero there voids the run. What must be observed for a
charge (not just a caller): (i) >= 1 update call; (ii) >= 1 refit with n_units >= 2 (else prune returns early at
ng_snn.py:365 and the score never decides anything); (iii) a neuter-A/B: s frozen at its first value changes the
survivor mask in >= 1 refit. If (ii) is never met at this run length, that is a STRUCTURAL finding reported
before any campaign (the live sleep prune never chooses) and the run is lengthened once to reach it; the
orchestrator is told.

## 4. P8

- **Reachable reds (each must fire, recorded before the campaign):**
  R1 frozen score (lambda=1, z frozen after birth): on the planted two-phase stream it must lose retention to D7.
  R2 inverted score (drop the highest s): must lose to random, which makes "random must lose" a reachable test.
  R3 lambda=0: must be byte-identical to the incumbent's survivor mask on every refit (the P2 port proof); a
  non-identity is a red on the build.
- **Control that is not the method:** RANDOM pruning at the matched prune fraction (same k per refit, seeded,
  only WHICH units differ), as in sleep/developmental_pruning.py and P-LL's `prune_mode="random"`. Second
  comparator: the incumbent memoryless score (P2's "better requires a measurement").
- **Per-item attribution (neuter each part on the same seeds):** leaky memory (lambda -> 0), normalization
  (sigma_c -> 1), contribution vs activity term (arm ACT), derived vs typed lambda (lambda fixed at DPAP's 0.999).
- **Deletion on a null, scale named.** A null writes `NULL-RECORD:` with units acted on, ticks, refits, seeds, mde,
  re-test state. Scale axis: **refits per run** (the mechanism's only new resource is history length). Null ->
  off the live path, `scale-retest` EXEMPT, one 10x-refits re-test, then deletion on a second null. A measured
  HARM vs the incumbent past the bar -> deleted, no re-test. D7 beats random but not the incumbent -> P2 keeps
  the incumbent; D7 is reverted (not adopted), recorded, and the P-LL score port stands only if byte-identical.

## 5. Endpoint and Sample size (P1)

**Primary endpoint (paired per seed):** held-out retention = accuracy on held-out rows of category set A, measured
at the first refit after a revisit of A, on a stream A -> B (long enough for >= 1 full buffer turnover) -> A
(`SyntheticPerceptStream`-style, bursty), all arms pruning the SAME k units per refit (k = the incumbent's own
drop count at that refit; a refit where the incumbent drops 0 is k=0 for all arms). Arms: D7, INC (incumbent),
RAND, ACT (DPAP activity term in the same trace), plus reds R1-R3. Secondary (reported, not deciding): units
regrown to re-reach pre-departure A accuracy; native-threshold behaviour (each arm's own drop rule).
**Hypotheses (one-sided):** H1 D7 - RAND > delta; H2 D7 - INC > delta. Holm across H1, H2 (alpha .05 family).
**SD source:** no prior paired SD exists for this endpoint. Pre-registered PILOT: DEV_SEEDS 9000-9007 (8 seeds),
used ONLY to estimate the paired SD of (D7-RAND) and (D7-INC) and to confirm R1-R3 fire; pilot seeds are excluded
from the confirmatory set (seeds from 21000 upward).
**Effect:** delta = max(1/n_A_heldout, 0.02) accuracy, n_A_heldout fixed by the stream design before the pilot;
a disclosed session call (smallest change one held-out row can register, floored at 2 points).
SD_pilot (8 paired differences, df=7) is taken as the UPPER 80% confidence bound of the pilot SD (chi-square, df=7),
so an underestimate cannot leave the cap underpowered; a blinded SD re-estimate at look 1 may raise the target,
never lower it.
**Target:** n = ceil(((z_.975 + z_.8) * SD_pilot / delta)^2) per hypothesis (Holm's first step at .025), the
larger of the two.
**Sequential:** 4 looks at 25/50/75/100% of target; Lan-DeMets O'Brien-Fleming spending; non-binding futility only
at a look whose mde (pilot SD, design alpha) <= delta; hard cap = target x 1.03 (OBF 4-look inflation, confirmed
by the simulation). Before the campaign: simulation with a planted null (FPR <= .05) and a planted delta (power
>= .8). Futility stop or cap without crossing reports the mde; INCONCLUSIVE unless mde <= delta (P8 item 4).

## 6. Unit tests written first (red proven before the code), tests/test_candidate_lifecycle.py unless noted

1. `test_leaky_survival_lambda0_is_heldout_prune` -- red: ImportError, then any mask difference vs
   `heldout_prune` on the pinned seed; proves the port of the incumbent (R3).
2. `test_leaky_survival_keeps_unit_earned_before_window` -- planted S matrices: unit u pays on refits 1-3, is
   redundant on refit 4; lambda>0 keeps u, lambda=0 drops it. Red: memoryless scoring.
3. `test_frozen_score_red_fires` -- the frozen-score arm FAILS test 2's assertion (the red is reachable).
4. `test_scores_follow_survivor_mask` -- after a prune s is reindexed by keep; planted unreindexed s -> mismatch.
5. `test_l3_and_infeasible_rules_preserved` -- all-redundant keeps exactly one; +inf never dropped; non-finite refused.
6. `test_lambda_derived_from_buffer_turnover` -- lambda changes when `buffer_cap` or rows-per-refit change; a typed
   constant fails.
7. `test_survival_state_roundtrip` (persistence path) -- s survives save/restore; dropped state -> red.
8. Existing pins: `candidate_lifecycle.main()` pins fingerprint `452866023` (seed 9000, 200 ticks, :267) and asserts
   a planted duplicate column is dropped. With lambda>0 live the fingerprint may change; a re-pin is legitimate ONLY
   if the lambda=0 arm reproduces `452866023` in the same commit (R3). The duplicate selfcheck plants the duplicate
   at BIRTH (s=0, first update = its own non-positive contribution, so it still drops); a duplicate with positive
   history is a separate, stated case.
9. `tests/test_lifelong_consolidation.py::test_utility_on_shared_trace_byte_identical` -- P-LL ranking and
   selfcheck identical before/after the port; red: off-by-one decay order.

## 7. Raising-ambition record

Axis: how much of the sleep prune's decision the survival score owns, and over how much history.
Rung 1: DPAP-faithful activity trace replacing the held-out cost (a proxy this file's own record rejects; kept
only as arm ACT). Rung 2 (PICKED): a leaky trace OF the held-out contribution inside P-EY, one shared trace
primitive merged with P-LL's utility, lambda derived from buffer turnover, persisted. Rung 3 (above): one survival
score governing every sleep pruner, synapse-level ones included (P-SR, P-DP), journaled per unit/synapse into the
lake. Excluded by: the row text ("the current scoring term only, not a second pruner") and P2/P4d's one-mechanism-
per-JOB rule (synapse pruning is a different job from unit pruning); proposing it would need its own row.
Outside judge: g5-reviewer (GO) and g5-reviewer-2 enforcer (AGREE).

## 8. Files the build expects to touch, and blockers

Touch: `src/snn_data_lake/growth/candidate_lifecycle.py` (LeakySurvival, scoring), `growth/ng_snn.py`
(per-unit s, reindex at :386-389), `growth/neurogenesis_engine.py` (rows-per-refit EMA, lambda, persistence of s),
`sleep/lifelong_consolidation.py` (utility on the shared trace), `instruments/sleep_pruner_census.py` (NOT_PRUNERS
entry for the new primitive if its name matches the vocab), tests above, one campaign instrument under
`instruments/`. Never the five `brainstem/` files; never `~/.snn_data_lake`.
Blockers / open: (B1) orchestrator ruling that the P-LL score port is in D7's scope (P2 forces one trace, but it
touches a second pruner's file); (B2) resolved: persistence is `growth_state_bytes`/`restore_growth_state`
(neurogenesis_engine.py:849/937), s rides it; (B3) D1 (active-bit slots) changes the
prune's write path: D7 must keep `keep`-indexed state compatible with "prune clears the bit"; serial merge order
with builder-1 needed; (B4) if the P3 check shows the live grower never reaches n_units >= 2 at a refit, the row
is structurally inert on the live path and must be reported before any campaign.

## Amendment A1 (2026-11-06, g5-builder-2 D7 agent; reviewer-4 #8608; before any code or data)

Append-only. The 17,178 B above (sha256 prefix 481f126e63d5) are unchanged. Where this amendment and the text
above disagree, this amendment governs. Nothing has been run. All line cites below were re-read at worktree
b2-d7-1106 @ 2f5a9c22.

### A1.B1 Age confound: OLD control, an age red, and deciding non-inferiority bars
- **New arm OLD (keep-oldest):** at the same k as every other arm (A1.B3), drop the k YOUNGEST units by birth
  order (highest row index; `fit(init_W=...)` keeps inherited units as the leading rows, neurogenesis_engine.py:721-724).
  It is a pure age score with no contribution term.
- **New deciding hypothesis H3:** D7 - OLD > delta on A-retention. D7 is credited only if it beats RAND (H1), INC
  (H2) AND OLD (H3).
- **New red R4 (the reviewer's planted input):** a sign/sigma bug making z_j > 0 for every unit, so that s_j grows
  with age. On the pilot seeds R4 must NOT clear H3 (its point estimate vs OLD must be below delta). If R4 clears
  H3, then H3 cannot separate contribution from age, and the criterion is redesigned before any confirmatory seed
  (P8 item 1: deleted, not weakened). A unit test pins R4's selection (test 10, A1.T).
- **Deciding non-inferiority (NI) bars.** These are an intersection-union: each must pass, each is one-sided at
  alpha .05, and none is in the Holm family. Margin delta_NI = delta, both D7 vs INC:
  NI-1, the grower's overall held-out next-category accuracy (its `_acc` slice, all categories), averaged over
  every refit from B onset to run end;
  NI-2, B-category held-out accuracy at the last refit of phase B.
  A failed NI bar blocks adoption whatever H1-H3 say.

### A1.B2 Tested rule = shipped rule
Two candidate live rules are pre-registered, and only one ships:
- **(K) the k-matched rule:** at each refit, drop the k lowest-s units, where k = the shadow incumbent's count on
  the same model (A1.B3). This is exactly the rule the matched-k campaign tests, so H1-H3 decide it directly.
- **(N) the native rule:** drop iff s_j <= 0 (section 2). N ships ONLY if, in the same campaign run natively, all
  of the following hold:
  H5: native D7 - native INC > delta on A-retention;
  NI-1 and NI-2 hold natively;
  **units guard U:** the one-sided 95% upper bound of the paired (D7 - INC) mean live units over the run is at most
  INC's mean units regrown on the A revisit. This bar is derived: D7 may carry extra units only up to what INC has
  to regrow;
  **compute guard C:** the one-sided 95% upper bound of the paired (D7 - INC) total `_solve_beta` calls over the run
  (fit + prune + regrowth, counted by the profiler) is <= 0.
- **Outcome:** if N fails any of these and K passes H1-H3 and NI, K ships. If neither passes, D7 is reverted under A1.B5.
- **Holm family:** H1, H2, H3, H5 (4 hypotheses; first step alpha .0125 one-sided, z = 2.24). The section 5 target
  formula is re-run with (2.24 + 0.84) in place of (1.96 + 0.84). The OBF looks, the cap rule and the simulation
  guard are unchanged.

### A1.B3 Matched k, exactly
k_t is computed by a **shadow incumbent on each arm's OWN model**:
- At refit t, the arm's current model and buffer give `heldout_prune`'s costs/base (candidate_lifecycle.py:226-234).
- k_t = len(drop) from `select_unearned(base, costs, 0.0)`. The arm then drops its own k_t lowest-ranked units
  (D7: lowest s; RAND: seeded uniform; OLD: youngest; INC: the shadow's own set). L3 applies: k_t <= L - 1.
- "Matched" therefore means the same k RULE on each arm's own state. It is the only form implementable live as
  rule K. After arms diverge their k sequences may differ, and per-arm total drops are reported.
- **Sensitivity analysis (reported, not deciding):** a schedule-matched variant in which every arm takes the INC
  run's per-call counts at the same refit index. This is the census `_ey_sabotage` / `schedule_of` pattern
  (sleep_pruner_census.py:740, :914), with shortfall counted as that code already does.

### A1.B4 Feasibility (k = 0 vacuity) and the growth gate
- **Pilot feasibility:** on EACH of the 8 pilot seeds, the shadow incumbent must drop >= 1 unit at some refit in
  phase B, and >= 1 A-born unit must be live at B onset. This is modeled on `match_feasible` (candidate_lifecycle.py:168),
  where an omitted or failed run counts as infeasible.
  If infeasible, the phase-B length (refits) may be raised ONCE before any confirmatory seed, and feasibility is
  re-checked on the same pilot seeds. A second failure = a STRUCTURAL finding (the incumbent does not prune in this
  regime): no campaign, and the orchestrator is told.
- **Confirmatory seeds with k = 0 throughout B** are kept in the analysis (difference 0), never dropped post hoc.
  Their fraction is reported.
- **Growth gate (P3 statement):** the live brain constructs the grower with `growth_gate=self._growth_gate_verdict`
  (brain.py:1574). A closed gate returns before fit and prune (neurogenesis_engine.py:662-683), so live D7 runs only
  on open-gate refits.
  The P3 profiler records the gate verdict per refit. Charge needs >= 1 OPEN-gate refit with n_units >= 2 and a
  changed survivor mask under the frozen-s neuter.
  The campaign runs gate-less (`growth_gate=None`), disclosed: it measures the prune whenever it runs. The P3 count
  gives how often it runs live.

### A1.B5 H2 null path and the HARM bar
- **H2 null** (D7 beats RAND but not INC, with mde <= delta; otherwise INCONCLUSIVE): write the NULL-RECORD (scale
  axis = refits per run). The D7 score leaves the live path (the incumbent score stays live; P2), with a
  `scale-retest` EXEMPT entry dated `since=<arc base>`.
  ONE re-test at >= 10x refits uses the same endpoint, bars, controls and k rule.
  A second null deletes the D7 score. The shared trace primitive survives only as P-LL's score, and only if its
  port was byte-identical (test 9).
  Nulls on H1 or H3 follow the same path.
- **Pre-registered HARM (deleted without re-test, P8 amendment item 4):**
  (a) the one-sided 95% UPPER bound of (D7 - INC) A-retention < -delta; or
  (b) the same bound for NI-1 or NI-2 < -delta; or
  (c) native only: the lower 95% bound of (D7 - INC) mean live units > 2x INC's mean regrown units.
  Harm is tested at every look, alongside the efficacy boundary.

### A1.n1 Persistence (P4b) and `_T_GROWTH_DELTA`
- s and the trace baselines are stored as OPTIONAL npz arrays (`survival`, `survival_meta`) in
  `growth_state_bytes`, with NO `GROWTH_FORMAT` bump. This follows placement's precedent (neurogenesis_engine.py:863-867).
- An old blob restores with s = 0 for every unit and cold baselines. An older build ignores the new arrays.
- `home.save_growth` decomposes the npz into a `_T_GROWTH_DELTA` chain (:832). The build first verifies, by reading,
  that the chain carries arbitrary named arrays.
  Test 11 proves s survives save -> lake rebuild -> restore. Red: the array is dropped from the chain.
  If the chain cannot carry it, that is a BLOCKER reported before code proceeds.

### A1.n2 Constants, the sigma_c = 0 guard, and the decay claim
- **The rows-per-refit EMA is removed.** H = the number of distinct refit intervals represented by the rows in the
  current buffer, counted from each row's arrival tick // `refit_every`. No rate constant.
- **sigma_c:** the SD (Welford) of all contributions c over the last H refits. Window = H, derived; no rate constant.
- **Guard:** if sigma_c is non-finite, or <= 0, or fewer than 2 samples exist, then z_j = c_j (unnormalized; the sign,
  and hence the lambda=0 decision, is unchanged). Test 12 plants sigma_c = 0.
- **Correction:** a contribution's weight after H refits is (1 - 1/H)^H ~ e^-1 ~ 0.37, i.e. one e-fold per buffer
  turnover. Its half-life is about H ln 2 refits. The section 2 text "halves over about one buffer turnover" is wrong.
  The mechanism is unchanged.

### A1.n3 Swallowed exceptions
`Brain._sleep_tick` wraps `self.grower.tick()` in `except Exception: pass` (brain.py:3370-3373). The P3 run
therefore adds an exception counter:
- the harness traces `exception` events (sys.settrace) in frames under `growth/`;
- it also calls the same tick path under its own counting try in a twin run.
Any exception raised from D7 code is a red on the build (a raising D7 would silently stop all growth live).

### A1.n4 Existing P-EY-family scorers (read, not taken on report)
- **`instruments/joint_mask_search.py`.** `_one_pass` (:185-205) is the incumbent's discipline over a `Meter` and calls
  `select_unearned(-base, costs)`. `RetentionSets` (:85) and `Meter` (:140) are imported live by
  `growth/growth_loop.py:705/843`. None holds a leaky score, so there is no merge.
  D7 must not change `select_unearned`'s signature or semantics: it only passes s as costs. Test 13: that module's
  existing tests and selfcheck pass unchanged.
- **Census `_ey_neuter`/`_ey_sabotage`** (sleep_pruner_census.py:735/740) already drive a full Brain with per-arm
  patches of `NGSNN.prune_unearned` and a per-call removal schedule.
- **Decision: NO new instrument.** The campaign extends the census's P-EY arm machinery (`_arm_patches`, `_scheduled`)
  with the D7 / RAND / OLD / R1-R4 patches. The A->B->A stream enters through the census's existing `teach` input.
  If `teach` cannot express it, the one extension is made inside the census module.
  Section 8's "one campaign instrument under `instruments/`" is withdrawn.

### A1.n5 Misquote corrected
ng_snn.py:350-353 says that magnitude of beta or activation energy "would be proxies for contribution", and that
"a proxy tuned on convenient data gets the answer wrong". Its "wrong three times" refers to the CAPACITY CONSTANT,
not to activity proxies. The section 2 sentence citing "activity proxies were wrong three times" is withdrawn.
The rationale for the contribution term rests on the docstring's general proxy principle. Arm ACT still measures
it rather than asserting it.

### A1.n6 Pre-mortem (assume D7 failed; why)
| Failure | Cause | Mitigation |
|---|---|---|
| 1 | live incumbent almost never prunes (k = 0) | A1.B4 feasibility + P3 open-gate count |
| 2 | age, not contribution, won | OLD arm + R4 (A1.B1) |
| 3 | positive history keeps stale units: unit and compute bloat | guards U, C; rule K fallback (A1.B2) |
| 4 | sigma_c unstable in the first refits causes spurious drops | the A1.n2 guard + test 12 |
| 5 | s silently reset by restart or delta chain | A1.n1 test 11; A1.n7 test 14 |
| 6 | an exception is swallowed by `_sleep_tick` and growth stops | A1.n3 counter |
| 7 | D1's slot/active-bit merge changes `keep` semantics | B3 merge order is the integrator's call |
| 8 | the synthetic A->B->A stream is unlike the live percept stream | credit only at the measured stream and scale (P4d not-claimed); P3 reports live k |

### A1.n7 Rebuild and cold start
`_refit` builds a NEW `NGSNN` every refit (neurogenesis_engine.py:704) seeded from the previous W/b. The rules:
- s transfers aligned to the inherited leading rows;
- new tail units get s = 0;
- the cold-start / width-mismatch branch (:735) resets s to zeros of the new width.
Test 14 `test_survival_across_refit_rebuild_and_cold_start` checks all three. Red: s kept on the old model object
(length mismatch or misalignment).

### A1.T Tests added (written first, red proven before code)
10. `test_age_score_red_selects_youngest_first`: R4's planted all-positive z ranks by age. The harness pilot asserts
    R4 does not clear H3.
11. `test_survival_through_growth_delta_chain`: s survives `save_growth` -> rebuild -> restore; red: the array is
    dropped from the chain.
12. `test_sigma_c_zero_guard`: sigma_c = 0 or NaN -> z = c, no division; red: an unguarded divide.
13. joint_mask_search's and the census's existing tests pass unchanged (contract of `select_unearned`).
14. `test_survival_across_refit_rebuild_and_cold_start` (A1.n7).
15. `test_shadow_incumbent_k_rule`: rule K drops exactly len(select_unearned(...).drop) units, L3-capped; red: k
    taken from another model.

### A1 on B1 (P-LL scope) and B3 (merge order)
- **P-LL scope: still OPEN (D-362).** Under D-362's principle ("P2 port-before-retire covers every live caller of the
  score being replaced"), the live callers of the REPLACED term (`heldout_prune`'s costs) are:
  `NGSNN.prune_unearned` (live), and the census P-EY patches (instrument).
  `joint_mask_search._one_pass` reuses `select_unearned` only, which is kept intact.
  P-LL is not a caller of the replaced term. Its port is driven by P2's one-mechanism rule for leaky scores, not by
  port-before-retire.
- **Build order until the ruling:** the P-EY change first; the P-LL port as a separate stacked commit that can be
  dropped. If it is dropped, two leaky-score implementations stay live as a disclosed P2 debt.
- **B3 merge order with D1:** the integrator's call. D7 keeps all per-unit state `keep`-indexed so that it can
  be rebased onto "prune clears the bit".

### A1 on B1, superseding the "still OPEN" note above: D-365 ruling (board #8636), option (a)
The row ships as TWO commits, in this order:
1. **Commit 1, a pure refactor with no behaviour change.**
   - It adds the `LeakySurvival` primitive (`decay(lam)`, `credit(delta)`, reindex, state) and moves P-LL's
     utility trace onto it.
   - Gate before any deletion: P-LL's ranking must be byte-identical on fixed inputs (test 9), and
     `lifelong_consolidation`'s selfcheck plus the census P-LL outcomes must be unchanged.
   - Only then is P-LL's inline `utility` arithmetic (lifelong_consolidation.py:179-181 and its task-boundary
     decay) deleted. P-EY is untouched in this commit.
2. **Commit 2, the behaviour change.** P-EY's held-out cost goes onto the primitive (section 2 + A1), measured
   under this PREREG (H1-H3/H5, NI, guards, reds R1-R4).
   - A null or harm in commit 2 reverts commit 2 only. Commit 1 stands on its own byte-identity proof.

The earlier fallback, a droppable P-LL commit with a disclosed P2 debt, is withdrawn: P-LL's port is required.

## Amendment A2 (2026-11-06, D7 agent; reviewer-4 #8657; before any code or data)

Append-only. The 31,226 B above (sha256 prefix 4fd7d8522549) are unchanged; where this amendment disagrees with
the text above, this amendment governs. Nothing has been run.

### A2.C1 R4 pinned, judged by a bound
- **Formula (test 10 pins it):** R4 sets z_j = |c_j| / sigma_c, with the A1.n2 guard (z_j = |c_j| when sigma_c is
  unusable). Every credit is >= 0, so s grows with the number of refits a unit has lived through. All other parts
  of D7 are unchanged (same lambda, same k rule).
- **Judgement is a bound, not a point estimate.** R4 runs as an arm on every pilot AND confirmatory seed. H3
  credits D7 only if the one-sided 95% UPPER bound of the paired (R4 - OLD) A-retention, at the deciding look, is
  below delta. That is an equivalence-style test that R4 does not beat age.
- **Failure routes:**
  - If the bound is >= delta at the deciding look, H3 cannot separate contribution from age: the criterion fails
    and D7 is not credited on H3 (P8 item 1).
  - The pilot reports the R4 - OLD bound only as a feasibility signal; no decision is taken on 8 seeds.

### A2.C2 Sample size for the full deciding set
- **Pilot SDs (DEV_SEEDS 9000-9007, each paired, each taken at its upper 80% chi-square bound, df = 7):**
  - (D7-RAND), (D7-INC), (D7-OLD): matched k;
  - (D7N-INCN): native;
  - (R4-OLD);
  - NI-1 and NI-2 (D7-INC): matched k and native.
- **Per-quantity targets (one-sided):**
  - H1, H2, H3, H5: n_h = ((2.24 + 0.84) SD_h / delta)^2 (Holm's first step for every h, conservative).
  - NI-1 and NI-2, each regime: n = ((1.645 + 0.84) SD / delta)^2, assuming a true difference of 0.
  - R4 equivalence: the same formula, assuming a true (R4 - OLD) of 0.
- **Fixed-sample target:** the max over all of the above.
- **Simulation (before any confirmatory seed) covers the full decision rule:**
  - the 4-hypothesis Holm family with OBF spending at each of the 4 looks;
  - the NI intersection-union, the R4 bound, and the HARM bounds.
- **Simulation checks:**
  - Under the global null it reports familywise FPR <= .05.
  - Under the planted effect (delta on H1-H3/H5, 0 on NI and on R4-OLD) it reports the power of the full
    CONJUNCTION (H1-H3 + both NI + R4 bound). Rule K's credit needs only H1-H3, NI and R4; native's needs H5 and
    guards U, C in addition.
  - If conjunction power is below .8, the target is raised until it reaches .8. The cap is the raised target
    x 1.03, confirmed by the same simulation.

### A2.C3 HARM (c) without a typed constant
A1.B5 (c) "2x INC's mean regrown units" is withdrawn. New (c) is the same derived quantity as guard U, judged in
the harm direction: the LOWER 95% bound of the paired (D7N - INCN) mean live units exceeds INC's mean regrown units.
- New (d): the LOWER 95% bound of the paired (D7N - INCN) total `_solve_beta` calls is > 0 (guard C's bar,
  harm direction).
- Scope: (c) and (d) are NATIVE-rule harms. They permanently block shipping rule N (no re-test). They do not delete
  rule K, which (a) and (b) govern.

### A2 non-blocking
- **Rule K tie-break:** when s ties, the higher row index (younger unit) is dropped first. This mirrors L3's
  "ties -> the lowest index survives". It is disclosed as age-favouring, and tie counts per refit are logged.
- **INCONCLUSIVE** (mde > delta at a futility stop or the cap): D7 is not adopted and stays off the live path. No
  NULL-RECORD deletion route is opened (P8 amendment item 4). The mde is reported. Only a new pre-registered run
  with enough seeds, funded by the orchestrator, can follow.
- **Crashed confirmatory seed:**
  - The seed is rerun ONCE, identically (the tick is deterministic).
  - A second crash STOPS the campaign and is reported as a build red (A1.n3). A crashed seed is never silently
    excluded.
- **Windowed sigma_c:**
  - "Welford over the last H refits" is a ring buffer of per-refit (n, sum, sum_sq), length = current H.
  - It is persisted in `survival_meta` as a float64 numeric array (compatible with `allow_pickle=False`).
  - Test 16 `test_sigma_window_roundtrip`: the window survives save/restore and resizes when H changes. Red: the
    window is dropped or stored as an object array.

## Amendment A3 (2026-11-06, D7 agent; enforcer #8728; before any code or data)

Append-only. The 35,463 B above (sha256 prefix 8fcec424a10c) are unchanged. Where this amendment disagrees with
the text above, this amendment governs. Nothing has been run. The cites below were re-read at b2-d7-1106 @ 2f5a9c22.

### A3.B1 Every live user of P-LL's utility goes into commit 1 (P2: count the survivors)
The four sites that read or write `LifelongConsolidator.utility` directly, all ported in commit 1:

| Site | What it does | Disposition in commit 1 |
|---|---|---|
| `faculties/wholistic_loop.py:485` | `self.con.utility = [u * TASK_DECAY for u in self.con.utility]`: a SECOND live copy of the task-boundary decay, with its own `TASK_DECAY = 0.15` (:108). Runs at Brain birth (engine/brain.py:547-559) | replaced by the consolidator's decay operation (`LeakySurvival.decay(TASK_DECAY)`); value unchanged |
| `instruments/sleep_pruner_census.py:786-797` | `_ll_top_utility` ranks by `-utility` and rebuilds the list by `keep` | ported onto the primitive's ranking and reindex |
| `tests/test_sleep_pruner_census.py:192-196` | reads utility | kept as a reader of a list copy; must pass unchanged |
| `tests/test_p4b_restart_restore.py:149, 709, 711, 718` | state-dict fixtures with `"utility": [floats]` | unchanged: the persisted format stays a float list (A3.C3) |

- **No silent overwrite.** `utility` becomes a read-only property returning a list copy, with NO setter. Any
  un-ported writer then raises at the write.
- **Birth-path test, run OUTSIDE the birth try.** Because brain.py's birth path wraps WholisticLoop in a try
  (where a failure would be swallowed), commit 1 adds test 18
  `test_wholistic_loop_byte_identical_after_utility_port`. It runs `WholisticLoop(...).run()` with the brain's birth
  arguments outside any try, and asserts byte-identical results before vs after commit 1 for:
  - the readouts the brain stores: `aggregate`, hence `_integration_competence` and `_integration_gain`
    (brain.py:557-559);
  - the consolidator's final unit order.
  Red: a reintroduced list assignment at :485 raises.
- **Survivor count, run in commit 1's gate:** grep over `src/` for a task-boundary decay or `utility` write
  outside the primitive (`utility\s*=`, `\* *TASK_DECAY`, `\* *self\.task_decay`) must return 0. The grep's known
  positive is :485 on the base commit, which must hit before the port.
- **Disclosed, not fixed by D7:** the duplicate typed constants `TASK_DECAY = 0.15` (wholistic_loop.py:108) and
  `task_decay=0.15` (lifelong_consolidation.py:105) are a P1 debt. D7 keeps both values byte-identical.

### A3.C2 Null vs harm (P8 amendment item 3), superseding section 4, A1.B5 and the D-365 block's "reverts"
- **A null on H1, H2 or H3, or rule N failing its guards without harm:**
  - The CALL SITE is unwired: `prune_unearned` scores with the incumbent term again.
  - The D7 scorer stays in the tree with a dated `dormancy_gate.EXEMPT` entry, disposition `scale-retest`, naming its
    NULL-RECORD and `since=<arc base on origin/main>`. No flag, no mode switch.
  - Commit 2 is NOT reverted.
- **Only a measured HARM reverts commit 2** (A1.B5 (a)/(b) as amended by A2). A2.C3 (c)/(d) are native-only harms:
  they block rule N permanently and revert only the native wiring.
- **Scheduling the one 10x-refits re-test.** The entry expires before the next pushed arc. So the re-test is
  pre-registered in the SAME commit as the NULL-RECORD, and it runs inside ARC7 under the integrator's lock or as a
  LIGHTRUN.
  - If it cannot finish before ARC7's closing record, the battery stays red as the gate requires. The orchestrator
    is told at once. D7 asks for no extension and adds no exit.

### A3.C3 P-LL lake record (P4b)
- P-LL state is written at brain.py:5250 and restored at :1155 as `"utility": [float, ...]`
  (lifelong_consolidation.py:143), with the finiteness refusal at :160-163. Commit 1 keeps that format: no new key,
  no format bump.
- **Commit 1's gate adds two checks:**
  - (i) the P-LL record bytes are byte-identical before vs after, on a fixed throwaway-home run;
  - (ii) a PRE-D7 record, captured at base 2f5a9c22 as a test fixture, restores through `load_state_dict` with an
    identical ranking. Non-finite values are still refused.
- **The prune never deletes or rewrites a lake record.** Growth records are append-only (`save_growth`,
  substrate/home.py:1426: the newest `_T_GROWTH` is current, older ones are history). s and its window enter only as
  new optional arrays in new records.

### A3.C4 A horizon that survives restart (P1(b))
- **Counter:** `NeurogenesisSelfImprove._n_refits`, incremented once per `_refit` call, open or closed gate.
  Persisted in `survival_meta`.
- **Per-row field:** `_buf_r`, a parallel list holding `_n_refits` at the row's arrival. It is appended and popped in
  lockstep with `_buf_x`/`_buf_y` (neurogenesis_engine.py:533-537), and is initialised beside them (:442-443).
- **H** = the number of distinct values in `_buf_r` (this replaces "arrival tick // refit_every" in A1.n2).
- **Hydrated rows** (`hydrate_transitions`, :257/:583) carry no interval. The build first reads whether a percept event
  carries a stamp that maps to a refit index.
  - If it does, `_buf_r` is derived from that stamp.
  - If not, hydrated rows get one sentinel interval. A `H_last` persisted in `survival_meta` is used as H until the
    buffer again spans >= `H_last` distinct intervals.
  - Either way, lambda after a restart is a deterministic function of persisted state.
- **Test 17** `test_horizon_reproducible_across_restart`: H and lambda are equal before save and after
  restore + hydrate. Red: no persisted `H_last` and no stamp, so H collapses to 1 and lambda to 0.

### A3.C5 The 0.02 effect floor
delta = max(1/n_A_heldout, 0.02) contains a typed statistical constant (0.02), which is a session call. It goes to the
orchestrator to ACCEPT or REPLACE. The replacement offered is delta = 1/n_A_heldout (the endpoint's own resolution,
with no typed floor). No pilot seed runs until the orchestrator has ruled.

### A3.m Tie order and infeasible removals
- **Tie order.** Every tie decision (the L3 survivor and rule K) orders by (s, raw cost_j, index).
  - c = cost - base can tie in floating point where raw costs do not, so the raw cost breaks those ties exactly as
    `select_unearned` does (candidate_lifecycle.py:203-207).
  - R3 (lambda = 0) is pinned against the incumbent's raw-cost order. Test 1 adds a planted near-tie case.
- **+inf removal costs** (an infeasible removal, :233):
  - The unit is non-droppable at that refit: it is passed to `select_unearned` as +inf for that call only.
  - It gets credit 0 that refit, so s stays finite and persistable.
  - It is EXCLUDED from the sigma_c window.
  - Test 12 adds the +inf case.

## Amendment A4 (2026-11-06, g5-builder-2; orchestrator D-375; before any data; prefix 42,302 B = f1c3478adeea)
- The effect floor 0.02 (delta = max(1/n_A_heldout, 0.02), s5) is ACCEPTED and FIXED as "orchestrator call D-375,
  under delegation" (not owner words), before any pilot data; never revised after pilot data. A3's C5 hold on the
  pilot is lifted by this ruling; the pilot measures SDs only.

## Amendment A5 (2026-11-06 20:54 CT, D7 agent; enforcer + D-389; before commit 1 / any data)

Append-only. The 42,706 B above (sha256 prefix 41169dcd51ec) are unchanged. Where this amendment disagrees with
the text above, this amendment governs. It answers enforcer #8928 under D-389. No code has been written and no data
taken. Cites were re-read at b2-d7-1106 @ 2f5a9c22.

### A5.B1a A backing field, and a tuple-returning property (supersedes A3.B1's "list copy, no setter")
- **The class owns a private backing field**, `LifelongConsolidator._utility`, held by the `LeakySurvival` primitive
  (commit 1).
- **The public `utility` is a read-only property that returns `tuple(...)`**: immutable, with no setter. Consequences:
  - `con.utility.append(x)` raises AttributeError;
  - `con.utility[i] += 1` raises TypeError;
  - `con.utility = ...` raises AttributeError.
  An unported writer anywhere therefore fails loudly. It is never silently dropped onto a copy.
- **Every in-class writer of utility (sleep/lifelong_consolidation.py), each moved onto the backing field and primitive:**

| Line | Today | Disposition in commit 1 |
|---|---|---|
| :121 | `self.utility = []` (init) | the backing field is constructed empty |
| :166 | `self.labels, self.utility = labels, utility` (`load_state_dict`) | backing field loaded from the float list; the finiteness refusal (:160-163) is kept before the load |
| :179 | `self.utility.append(1.0)` (birth) | primitive `add_unit(credit=1.0)` |
| :181 | `self.utility[uid] += 1.0` (familiar hit) | primitive `credit(uid, 1.0)` |
| :202 | `self.utility = [self.utility[i] for i in keep]` (`_prune_to_budget`) | primitive `reindex(keep)` |
| :246 | `self.utility = [u * self.task_decay for u in self.utility]` (task boundary) | primitive `decay(self.task_decay)` |

- **Readers are unchanged.** Line :197 (the ranking) and :143 (`state_dict` emits `[float(u) for u in ...]`, the
  same list format) read through the tuple.
- **Outside the class:**
  - wholistic_loop.py:485 calls the consolidator's decay operation (A3.B1);
  - the census `_ll_top_utility` (sleep_pruner_census.py:789/:794) uses the primitive's ranking and `reindex`;
  - test readers read the tuple.
- **New red (test 19) `test_utility_in_place_write_raises`.** A planted `con.utility.append(1.0)` must raise, and a
  planted `con.utility[0] += 1` must raise. Both pass silently on today's code (a list), which proves the red is
  reachable.

### A5.B1b The survivor check, anchored and covering in-place writes (supersedes A3.B1's grep)
- **Pattern** (ripgrep over `src/`; three alternations):
  `\.utility\s*=[^=]`, `\.utility\[[^\]]*\]\s*[-+*/]?=[^=]`, `\.utility\.(append|extend|insert|pop|remove|clear)\b`.
- **Known positives at base 2f5a9c22.** These MUST hit before commit 1, or the check itself is void:
  - wholistic_loop.py:485;
  - lifelong_consolidation.py:179, :181, :121, :166, :202, :246.
- **Allowed hits after commit 1:** none on `.utility`. The backing field is `._utility` inside `LeakySurvival`/
  `LifelongConsolidator` only. The `\.utility\b` anchor does not match `._utility`, because the preceding character
  is `_`, not `.`.
- **reasoning/godel_machine.py:90 (read):** `self._utility = utility` stores GodelMachine's PINNED external
  judgment function, a callable measuring a worktree. Its `utility` property (:97-98) returns `self._util`.
  - It is a different concept (proof utility, not a per-unit survival trace) and is not a P-LL score.
  - Disposition: OUT OF SCOPE, untouched. The anchored pattern does not match it (`self._utility` has no
    `.utility`; `@property def utility` is not an assignment).
  - Commit 1's gate asserts that the pattern's post-port hit count is 0 with godel_machine.py present. This makes the
    non-match a checked fact, not an assumption.

### A5 Conditions
- **INCONCLUSIVE is not a null (P8 amendment item 4).** A result whose mde (pilot SD, design alpha, seeds reached)
  exceeds delta is INCONCLUSIVE. It writes no NULL-RECORD and earns no `scale-retest` disposition. D7 stays off the
  live path (not adopted). Only a re-run with enough seeds for power .8 can produce the null that a 10x re-test
  answers.
- **The 10x axis in units.** "Refits" means **prune decisions per run**: `_refit` calls that pass the growth gate
  and reach `prune_unearned` with n_units >= 2 (in the gate-less campaign, every refit with n_units >= 2). The
  re-test runs >= 10x the null run's mean prune decisions per seed, by lengthening phases A and B. It uses the same
  endpoint, bars, controls, k rule and seed-count rule.
- **The hydrate path (A3.C4 settled).** Percept events carry only session/pseq (neurogenesis_engine.py:257-290), so
  the sentinel + `H_last` fallback is the ONLY path.
  - The call site is `restore_transitions` (:566-587). Its buffer assignment (:583,
    `self._buf_x, self._buf_y = out["x"], out["y"]`) also sets `self._buf_r = [-1] * len(out["x"])`.
  - **A sentinel row counts as ZERO intervals.** While any sentinel row is in the buffer,
    H = max(distinct non-sentinel `_buf_r` values, persisted `H_last`). Once the last sentinel row is popped,
    H = the distinct count alone.
  - Test 17 covers the sentinel case and the transition back.
- **Test 18 compares the WHOLE result dicts.** Both `WholisticLoop(...).run()` results the brain takes at birth
  (`_whole` and the spine-removed `_sum`, brain.py:547-563) are compared whole, before vs after commit 1, every key
  included. That covers the stored `_integration_competence`, `_integration_retention`, `_integration_gain` and
  `_integration_ok` (:557-562).
- **m (clock time):** this header carries a clock time. A3 (date only) was written at about 19:3x CT. A4 was not
  written by this agent. Both headers are left untouched (append-only).
- **Erratum A5 (20:56 CT):** the line above saying A3 was written "at about 19:3x CT" is withdrawn. This agent did not record A3's clock time, and the time is unknown. The file mtime and the board record are the only evidence of when A3 was written.

## Amendment A6 (2026-11-06 21:26 CT, D7 agent; reviewer-4 #8961 non-blocking note; before commit 1)
Append-only; the 48,747 B above (sha256 prefix a4df799004e5) are unchanged.
- **B1b survivor list, one site added:** `instruments/sleep_pruner_census.py:794`. This line was read, and it is
  inside `_ll_top_utility`, the census's P-LL sabotage arm:
  `self.utility = [self.utility[i] for i in keep]`
  It is a rebind write and a known positive at base 2f5a9c22 for the anchored pattern `\.utility\s*=[^=]`.
- **Disposition (commit 1):** the line is ported onto the primitive's `reindex(keep)`. The reader at :789 (the
  ranking by `-utility`) reads the tuple.

## Amendment A7 (2026-11-06 21:27 CT, D7 agent; location of the primitive; before any code)
Append-only; the 49,409 B above are unchanged.
- **The location was provisional.** Section 1 named the primitive `candidate_lifecycle.LeakySurvival` "(name
  provisional)".
- **Reason for moving it:** `growth/candidate_lifecycle.py:18` imports torch at module top.
  - P-LL (`sleep/lifelong_consolidation.py`) and WholisticLoop are stdlib-only. `faculties/wholistic_loop.py:70`
    states "the default path stays pure stdlib".
  - WholisticLoop runs at Brain birth inside a try that swallows errors. A torch import on that path would
    therefore fail SILENTLY on a torch-less host.
- **Chosen home (orchestrator, option A):** `LeakySurvival` is defined in `sleep/lifelong_consolidation.py`
  (stdlib). Commit 2's `candidate_lifecycle` imports it from there. No new file.
- **New test 20** `test_lifelong_and_wholistic_import_without_torch`, in a subprocess with a clean interpreter:
  importing `snn_data_lake.sleep.lifelong_consolidation` and `snn_data_lake.faculties.wholistic_loop` must leave
  `"torch"` out of `sys.modules`.
  - Red: a planted `import torch`, injected into the subprocess before the imports, must make the same assertion
    fail.

## Amendment A8 (2026-11-07 00:20 CT, builder-2; D7 build agent conflict report; before any commit)
Append-only; the 50,657 B above (sha256 prefix b5fe0952661c) are unchanged.
- **Conflict.** A3's table row for `tests/test_sleep_pruner_census.py:192-196` says "must pass unchanged". A5.B1a
  supersedes A3.B1 and makes `utility` a tuple, and says "test readers read the tuple", but it names no test edit.
  Two existing equalities compare `utility` with a LIST and would go red on type alone:
  - `tests/test_sleep_pruner_census.py:196`: `ll.utility == expect_u`
  - `tests/test_p4b_restart_restore.py:718`: `(e.n_units, e.labels, e.utility) == (0, [], [])`
- **Ruling (A5.B1a governs).** Each of the two readers gets exactly one reader-only edit: the `utility` operand is
  wrapped in `list(...)`, giving `list(ll.utility) == expect_u` and `list(e.utility)`. No other change is made, and no
  expected value, no fixture and no other assertion moves. The persisted format stays a float list (A3.C3), so
  :149/:709/:711 are untouched.
- **Rejected:** a list subclass or an `__eq__` override making a tuple compare equal to a list. It would hide exactly
  the type change that test 19 proves.
- **Check.** Both edited tests must be green after the build. Each line must also fail on the base code if its
  expected value is planted wrong (the comparison still bites). The diff on each test file is exactly 1 line.

## Amendment A9 (2026-11-07 06:31 CT, builder-2; reviewer-2 #9088 CHALLENGE on A7 test 20; before any commit)
Append-only; the 52,071 B above (sha256[:12] 35d815620798) is an exact prefix.

A7's test 20 (`test_lifelong_and_wholistic_import_without_torch`, asserting "torch" not in sys.modules) is WITHDRAWN.
Reviewer-2 is right on P7 (POLICIES P7: a stdlib-purity argument is not a rejection; torch is an unconditional core
dependency, so a torch-less host is not a supported configuration and carries no structural argument). The stdlib
placement of LeakySurvival in sleep/lifelong_consolidation.py (A7 LOCATION) stays; only the purity gate goes.

The hazard A7 named is P3-shaped and is what the replacement checks: Brain birth runs WholisticLoop inside
`try: ... except Exception:` (engine/brain.py, the integration block), which on ANY failure sets
`_integration_competence = 0.0` and continues, so a broken LeakySurvival import or constructor would leave the
faculty silently absent.

**Replacement test 20** `test_birth_constructs_wholistic_loop_on_leaky_survival` (tests/test_lifelong_consolidation.py):
1. Throwaway NORD_HOME (tmp_path, never the live lake). Birth a brain through `make_brain(seed=7)` as
   tests/test_p4b_restart_restore.py does. Assert `brain._integration_competence > 0.0` (the birth block ran the loop;
   0.0 is exactly the swallowed-failure value).
2. Assert `type(WholisticLoop(hard=True, seed=7).con._utility) is LeakySurvival` (the class the faculty holds).
3. Planted red, in the same test: monkeypatch `LeakySurvival.__init__` to raise ImportError, birth a second brain in a
   second throwaway home, and assert its `_integration_competence == 0.0`. That proves the reading in step 1 flips when
   the primitive breaks, so a pass in step 1 is not a pass that cannot fail.
Cost: two births. If the measured wall time exceeds 60 s, mark it with the suite's existing slow marker (named in the
test), not a skip. No other test changes; tests 1-19 and A8 stand.

## Amendment A10 (2026-11-07 06:33 CT, builder-2; D7 agent runtime report green_run_A9_try1.log; before any commit)
Append-only; the 54,065 B above (sha256[:12] 6e4eeb3cfb01) is an exact prefix.

A9's hazard statement and its step 3 are CORRECTED by runtime evidence. With LeakySurvival.__init__ planted to raise
ImportError, make_brain(seed=7) raises at engine/brain.py:475 (`self._ll = LifelongConsolidator(...)`, the P-LL birth
block, which is not inside any try), so birth never reaches the swallowing integration try. A broken LeakySurvival
import or constructor therefore fails birth LOUDLY. Only a failure that first occurs inside WholisticLoop's own use of
the primitive is swallowed (it sets _integration_competence = 0.0).

Replacement for A9 step 3 (steps 1 and 2 unchanged):
- 3a (swallowed path, the P3 hazard): monkeypatch LeakySurvival.decay to raise ImportError; birth a brain in a second
  throwaway home; assert birth completes and its _integration_competence == 0.0. Basis: WholisticLoop.run calls
  con._utility.decay at every task boundary (faculties/wholistic_loop.py:485). If birth instead raises, that is a
  finding (decay reached outside the integration try) and is reported, not worked around.
- 3b (loud path, pinned): monkeypatch LeakySurvival.__init__ to raise ImportError; assert make_brain(seed=7) raises
  ImportError (pytest.raises) in a third throwaway home.
No slow marker: measured wall time is far under 60 s (one birth about 1 s).
