<!-- Verbatim copy, 2026-12-05, of lanes\research-1016\design\DESIGN.md (local, outside the repo), for the cloud G3 build. Draft branch, uncertified, not for main. -->

# ONE-GROWER DESIGN (lane grower-design-1016, 2026-10-16)

Design only; read-only against SNDL. Code read on int3 (`/mnt/c/Users/vinhl/.codex/worktrees/sndl-g8-m2/spiking-neural-data-lake`,
claude/int3 b24ea8e7); paths are under `src/snn_data_lake/` unless `tests/`, `specs/`, `docs/`; lines are int3's.
The graph is main `fbb1f38e`, used to orient only. Owner rulings applied: #3403 items 1, 3, 4; #3423 choice 1.

## 1. INVENTORY: every unit-birth site in src

The live root is `engine/learn_daemon.py:369` `make_brain` -> `:411` `b.tick()` -> `Brain.tick` (`engine/brain.py:3788`),
which runs `_enter_sleep` (`:3797`), `_sleep_tick` (`:3802`) or `_wake_tick` (`:3804`). The census was a read-only sweep
of all of src. Every LIVE row below was re-checked by grep.

| # | Birth site | Live? (call path) | Unique capability (port FIRST, P2 honesty guard) | Disposition |
|---|---|---|---|---|
| B1 | `growth/ng_snn.py:542` `NGSNN.fit` (pool: `candidate_lifecycle.draw_and_score`/`select_block`, `ng_snn.py:534,536`), driven by `growth/neurogenesis_engine.py:632` `_refit` | **LIVE**: `brain.py:3253` `_sleep_tick` -> `neuro.tick()` (`neurogenesis_engine.py:589`) -> `_refit` every `refit_every`. Wake feed `brain.py:2472` `neuro.observe` | The only grower persisted to the lake (`_flush_growth` `brain.py:5001`, called from `_enter_sleep` `:3681` and `close()` `:5992`; restore `:1489`). Grow-on-top retention (`:702-708`). Earn-your-place prune (`:720`). T047 gate consult (`:670-688`). The int3 percept journal (`_attach_percept_transitions` `brain.py:5646`, `_record_percept` `:5678`, `restore_transitions` `neurogenesis_engine.py:566`). Online delta readout (L1c). Placement that follows survivors (`:725-730`) | **MERGE-INTO** the one grower as its percept Problem adapter |
| B2 | `neurogenesis_engine.py:937` `restore_growth_state` (re-derives placement `:1022`) | **LIVE** at construction (`brain.py:1489`, persist only) | Restart with grown substrate (`tests/test_brain_growth_restart.py`) | **MERGE-INTO** the grower's restart, rebuilt from the journal |
| B3 | `growth/growth_loop.py:496` `GrowthLoop._grow` -> `Ledger.record_units` (`:266`) | **NOT LIVE**. Constructed only in `growth_loop.py:1082` (`main`), `tests/test_growth_loop.py`, `tests/test_batch_reconciler.py` | Problem-keyed, budgeted (`BudgetValues`, `_may_grow` `:486`), certificate-gated (`capacity_certificate.diagnose`), write-ahead immortal birth rows (`_birth_row` `:319`), labeled and ticketed admission (`make_admission` `:413`), terminal ledger states, reconciler | **MERGE-INTO** the one grower as its loop, ledger and trigger |
| B4 | `growth_loop.py:956` `CanonicalGrowthAdapter.admit` -> `brain.py:5231` `_g9_apply_source` -> `grown_code.py:210` `admit_rows` | **NOT LIVE**. `CanonicalGrowthAdapter(` appears only in tests (`tests/test_g9_first_budget.py:47`, `tests/test_g9_growth_adapter.py:70`) | The only Brain-bound, sign-ENFORCED birth (`_check_unit`, `check_feed`, `clip_to_sign` via `readout/posed_problem.py:439,515,980`). Durable birth before installation (`brain.py:5254`) | **MERGE-INTO**: becomes the taught-problem adapter of the one grower, unchanged |
| B5 | `brain.py:5199-5212` `_g9_replay_event` op=`admit` -> `PosedActor.expanded` (`posed_problem.py:742`) | LIVE at boot only (`_r2_boot` `brain.py:357`); it replays rows that no live writer produces | Re-gates on restore (`require_admissible`) | **MERGE-INTO** the grower's restart replay |
| B6 | `growth/growing_learner.py:89` `GrowingLearner.observe` (`prototypes.append`): arm (`engine/autonomous_loop.py:279,2030`), vision/audio (`brain.py:1852,1869,1872`), affect (`faculties/affect_integrator.py:114,172`; `brain.py:1089,2688`) | **LIVE** (wake novelty) | Category producer: its unit id IS B1's target label (`brain.py:2472`). Prototypes persisted by `_flush_prototypes` (`brain.py:5042`) | **EXEMPT-with-reason** (lead ruling 23 scope rule, `gates/unit_label_gate.py` OUT_OF_SCOPE block): a prototype is a vector-quantization code, not an engine neuron, and it is the grower's INPUT, as G2 rank 6 allows. **Owner ruling O-A** (below): confirm, or fold the arm learner's recruitment into the grower |
| B7 | `sleep/lifelong_consolidation.py:135` `_observe` (a private `GrowingLearner`) | **LIVE**: built at `brain.py:431` on synthetic `_make_tasks`; `learn_task` at `_enter_sleep` (`brain.py:3572`) | Budgeted grow+prune and an old-task retention probe (`_ll_retention`, `brain.py:3574`). NOT persisted (P4b). Learns synthetic tasks, not the brain's own problems | **RETIRE** after its A/B (T7). Port: the retention probe already exists as `growth_loop.retention_ok` (`:101`). Its finite replay buffer is NOT ported (REFUTED: finite-buffer replay as growth companion, NORD_GROWABLE) |
| B8 | `faculties/time_cells.py:319` `grow` / `:443` `grow_if_earned` | **LIVE** in the wake tick (`brain.py:2618-2621`). Default ON (`brain.py:1002`: `!= "0"`), although the comment at `:2611` says "opt-in via =1". **That is a map/territory conflict.** | Earned-only LIF time-cell growth, saved by `_time_clock.save()` | **EXEMPT-with-reason** (a timing basis, its own job; out of lead ruling 23's engine scope). Owed separately: fix the comment, and check that `save()` writes to the lake (P4b, UNCONFIRMED) |
| B9 | `faculties/reasoning_curriculum.py:249-262` `_route(grow=True)` | **LIVE** at `_enter_sleep` (`brain.py:3546`) | Reasoning codebook | **EXEMPT** (out of scope per `unit_label_gate.py:436-439`) |
| B10 | `growth/similarity_sized_growth.py:235` `route_or_grow` | NOT LIVE in practice: reached only via `wholistic_loop.py:370` under `similarity_sized=True`, which Brain never passes | Dissimilarity-sized cohort | **RETIRE**. Re-entry only as T13's A/B'd cohort-size arm inside the grower (one sizing rule, G1 rank 6) |
| B11 | `growth/function_preserving_growth.py:141,158` | Boot diagnostic only (`brain.py:540` -> `self_improvement_suite.py:187`) | Bit-exact Net2Net split | **EXEMPT** (instrument rung) |
| B12, B17 | `ng_snn.py::_novelty_control`; `faculties/percept_surprise.py:284` `_NoveltyBaseline` | Controls only | Controls that exist to lose | **EXEMPT** |
| B13 | `reasoning/developmental_loop.py:138` `GrowableSTDP.maybe_recruit` | NOT LIVE (`main()` only, no importers) | none | **RETIRE** |
| B14 | `readout/laminar_local_readout.py:211` `grow` | Never called | none | **RETIRE** the method |
| B15 | `readout/growable_readout.py:241,280` | NOT LIVE | readout widening | **EXEMPT** (listed OUT_OF_SCOPE) |
| B16 | `growth/growth_program.py:213` `GrowthNode.divide` | NOT LIVE (`main()` `:258`); its `GROWABLE` constant is live | none beyond the demo | **EXEMPT** (self-check) |

Not births (synapses or fixed populations only): `structural_rewiring.rewire`, `batch_reconciler`, `arealization`,
`grown_feed`, `feed_readout`, `growable.GrowthCoordinator`, `neuron_zoo`, `heterogeneous_microcircuit`, `reservoir/`,
`plasticity/`.

B1-B5 merge; B7, B10, B13, B14 are "the stale ones", each deleted with its §4 A/B.

## 2. THE ONE GROWER

**Owner.** `Brain` owns exactly one `Grower` (new module `growth/grower.py`, replacing `self.neuro`). The `Grower`
holds one ledger and a set of Problems. Each Problem is an adapter with the interface `GrowthLoop` already defines
(`diagnose() / admit(units, labels, ticket) / attempt(epochs) / segment`). There are two adapters:
- `PerceptProblem`: the B1 refit moved verbatim. Its standing problem id is `self.next_percept`, and its learner is
  NG-SNN.
- `TaughtProblem`: B4's `CanonicalGrowthAdapter`, unchanged.

`candidate_lifecycle.py` stays the one admission core: draw, score on residual, select block, held-out prune. It is
already shared (`ng_snn.py:52`). `growth_stop.GrowthStop` stays the one stop rule, keyed by region (refit evidence)
and by problem (budget). `NeurogenesisSelfImprove` and `GrowthLoop` are both deleted at T6. This is a P2 MERGE: one
mechanism supersedes both, with no flag and no mode switch.

**Ledger.** `growth_loop.Ledger` (moved into `grower.py`) holds immortal `_T_GOAL` rows: `problem`, `unit` (birth,
write-ahead, carries the weights), `sleep_save` (verdict), plus two new kinds, `membership` and `region` (§3). The
percept problem gets ledger rows like any other problem. **Owner ruling O-B:** `Ledger._refuse_path`
(`growth_loop.py:106`) refuses the live home by G3 pre-registration 2.12a. The Brain-owned grower must write its ledger
to THE lake (P4b). Lifting 2.12a for the Brain-owned instance is a policy act, not a code detail.

**Trigger (one, no new stream).** Grow for problem p only when all three hold:
1. p's solved predicate fails (held-out, fixed at pose time; P4d).
2. `GrowthStop.should_grow_problem(p)` allows the next whole batch (budget pause).
3. The adapter's diagnosis licenses it. For taught problems that is `capacity_certificate.diagnose` (CAPACITY / STATE /
   STATE+CAPACITY; DATA means CONTRADICTORY). For the percept problem it is the incumbent T047 refit verdict
   (`GrowthStop.should_grow("cortex")`) together with Eq. 7 consistency inside the pool.

**No plateau stream is added.** That is how this design avoids T092's three debts, rather than paying them (§5).

The percept problem's solved predicate is: held-out accuracy > max(majority, persistence) on the same slice
(`neurogenesis_engine.py:608`), plus a noise band read off the paired-seed repeatability. That band is a disclosed pick.
For a standing problem, "new teaching" means a buffer that has turned over by at least `holdout` new journaled
transitions. **Design call D-1:** that rule must be pre-registered at T5.

**Birth: propose at attempt, commit at sleep (#3423).** One invariant covers both adapters. **A unit is committed or
pruned only by a sleep that did not birth it, and it is judged on data that did not fit it.**
- *Proposal.* The adapter births a candidate batch. `place_labeled` labels it, `require_admissible` gates it, and the
  birth row is journaled write-ahead (B3's path). For taught problems this happens inside the wake-side attempt
  (`GrowthLoop.run`). For the percept problem, the refit at sleep k proposes its tail units. The data that fit them is
  the wake journal before sleep k.
- *Grace.* A candidate is active but unjudged. A taught candidate is born with zero fan-out, so its outputs are
  byte-identical at birth (G1 rank 4). A percept candidate is scored live on the wake percepts that follow
  (`live_correct`, `neurogenesis_engine.py:434`), and none of those percepts entered its fit.
- *Commit.* At the next sleep, `candidate_lifecycle.heldout_prune` runs on the post-birth slice. Its result writes one
  `sleep_save` row per candidate: `{sleep_id, mask_digest, verdict: kept|pruned}`. This is G6's A12 protocol, which
  `check_saved` (`gates/unit_label_gate.py:345-365`) already enforces: PENDING until committed, REFUSED on a missing
  field or a Dale mismatch. No writer of `sleep_save` exists in src today (grep), so this design builds the first one.
  A pruned unit leaves the active network. Its lake row stays (P4d).
- **Owner ruling O-C:** for the percept problem the proposal is DRAWN at sleep k, not at wake. Wake only journals the
  data. Drawing the candidates at wake would move the NG-SNN pool draw onto the wake tick. Confirm that the invariant
  above satisfies #3423, or order wake-time draws (with a cost measurement).

**Placement.** `placement.place_labeled` is the ONE labeling function for every grown unit. That retires both rows of
`KNOWN_UNGATED_CREATION_SITES` (`unit_label_gate.py:413-424`) and both rows of `KNOWN_UNGATED_ROW_GROWTH` (`:427-435`):
the shrink-only ratchet goes to 0. Each label carries position, layer, Dale sign, birth territory and problem id. Labels
are claimed as **provenance only**. Placement was a measured null with no consumer
(`specs/022-unified-brain-arc/evidence/s1-placement-null.md`), and this design claims no charge for it until a consumer
reads it (T13 and wiring below).

**Wiring.** `growth/wiring_prior.py` stays the ONE attachment rule for grower-made synapses (taught return
attachments). Disclosed: NG-SNN units have input rows only, so wiring does not reach them.

**Sign (D, C1-C6).**
- C1: one sign source per region, as data in `growth/cortical_prior.py` `entry()`.
- C2: the sign is drawn at birth under a recorded seed, journaled with `sign_source`, and immutable (`check_saved`).
- C3: the sign is enforced at every deposit and restore. **This closes D's live-path debt.** NG-SNN units' outputs are
  the readout rows `beta`, and nothing clips them today (D §1, re-confirmed by grep). T4 makes the readout solve
  sign-constrained (E rows ≥ 0, I rows ≤ 0) and runs `_check_unit` at commit and restore. This changes the fingerprint,
  so it is measured, never assumed (T4).
- C4: no cortical layer on a non-cortical unit.
- C5: the sign keys on the BIRTH territory, never on functional membership. This is why birth territory stays on the
  birth row after §3.
- C6: the load-bearing arm (R-D5).
- Non-cortex admission (D's YES-WITH-CONDITIONS) is **owner ruling O-D**. #3403 as quoted does not answer decision 2.
  `ADMISSIBLE_REGIONS` stays `{"cortex"}` until it is answered.

**Learning rule (local only).** Taught units: `growth_loop.trace_train` (LOCAL, `:46-55`). Percept units: NG-SNN
`fit` stays DIRECT_SOLVE as adjudicated (`neurogenesis_engine.py:62-70`; no gradient, no transport); the online delta
readout as `gradient_claim_gate` classifies it. No backprop, no weight transport; a gradient claim owes cosine > 0.5.

**Retention.** Each commit runs `retention_ok(before, after, F_bound)` on every SOLVED problem (learning OFF); a
breach prunes that sleep's candidates (P4d's rule, over all problems).

**Persistence (P4b, one lake).**
- The birth rows are THE unit record.
- The `_T_GROWTH_DELTA` growth blob shrinks to what rows cannot carry: `beta`, the batch beta, the trajectory and RNG
  cursors. It also carries a digest of the active W it was built from. Two copies of W with no check would be a second
  unit record.
- The int3 percept journal (`percept` events, `pseq` gaps, `proto_boot`/`proto_flushed`) is the percept problem's
  teaching record. It is unchanged.
- `_flush_growth` stays ONE mechanism with TWO callers.

**Restart.** In order: fold the ledger (`batch_reconciler` refuses gaps); rebuild the active set (births minus
committed prunes; PENDING restored as candidates); rehydrate the percept buffer (`restore_transitions`); load the blob
and verify its W digest against the rows (mismatch REFUSED and named, never repaired). `tests/test_brain_growth_restart.py`
stays the pinned red; a planted-divergence red follows the `lake_rebuild_gate` pattern.

## 3. REGION BIRTH as functional membership

**Membership.** At each commit, take the committed units of all problems. Compute each unit's functional signature:
its rate vector on a fixed, journaled probe set (held-out percepts and taught validation items). Build a weighted
co-activation graph. Compute membership with ONE method. The method is chosen once by the P2 benchmark that already
exists in `instruments/unit_organization.py`: `planted_blocks` (`:349`) vs `random_graph` (`:372`).
- **Arms:** graph-tool `minimize_blockmodel_dl` (SBM; owner item 4) vs `best_partition` (Louvain, `:439`).
- **Score:** planted recovery via `growth_coverage_gate.nmi`/`adjusted_rand` (`:322,346`) against the frozen bar
  NMI ≥ 0.9, across block counts, plus the null. G(n,m) must give one block. A method that reports more than one block
  on the null fails it.
- **Survivor:** the winner becomes THE membership method and the loser's code is deleted.
- **If SBM wins:** graph-tool is a required extra; absent, membership is `UNAVAILABLE`, never a Louvain fallback (two
  live methods). It is not importable here today (`ModuleNotFoundError`). P7: suite green without it; no graph-tool
  state file is stored (P4b).

**Region birth.** A block that persists across two consecutive commits becomes a region. Blocks are matched by maximal
Jaccard overlap, a disclosed pick. Its birth writes a `region` row `{region_id, member unit ids, sleep_id, method,
probe digest}`. Membership changes write `membership` rows. Neither row ever rewrites a birth row: membership is
mutable, the birth territory is not (C5). This keeps region birth inside the one grower as an event, not a code path
(G2 §composition).

**Charge.** A region is charged only when neutering its members (`candidate_lifecycle.silence_units`) changes a
measured held-out outcome of its problems by more than neutering a random member set of the same size and sign mix,
under paired seeds. This is the "charged" definition already in POLICIES:266-271, and the random set is the control.
It runs as REVIEW §6's extension of G7 T2:
- Arms: (a) H01 prior; (b) shuffled positions; (c) functional membership through one real consumer; (d) random
  balanced membership; (e) consumer neutered.
- Input: the int3 journaled percept stream.
- Planted-split recovery is the red that must fire first.
- REFUSED if no pre-registered growth-substitutes-for-learning segment exists.

**What replaces the P4d map label.** The P4d label field `region` changes meaning:
- At birth it becomes `territory`: the map cell, used for the sign source and provenance.
- The brain's REGION is the unit's current functional membership.
- `unit_label_gate._check_region` keeps checking the birth territory.
- A new `check_membership` checks that each `region` row names committed units only, and that its method and probe
  digest resolve.

**POLICIES text that must change** (owner-approved before landing, per the constitution scope rule):
- P4d's "A region is a LABEL read off the map and measured".
- The provenance clause of P4d's gate specification ("region label").
- P3's ANATOMY IS DATA re-keying ("named" / "charged").
- The P0 growth row (the incumbent names `neurogenesis_engine.py`).

Draft directive paragraph (for P4d, after "Organizing unit"):

> **Functional regions (owner, 2026-10-16, #3403 items 1 and 3; #3423).** A region is a FUNCTIONAL MEMBERSHIP of
> committed grown units, computed at sleep commit by the one membership method that won the planted/null benchmark, and
> journaled in the lake as region and membership rows; it is never a code package and never a map label. Every grown
> unit still carries its birth TERRITORY on the map (position, layer, Dale sign drawn from that territory's recorded
> E/I composition, and the problem that licensed it); the sign keys on territory and never on membership. Region birth
> is an event of the one grower: a block that persists across two consecutive commits. A region is charged only when
> neutering its members changes a measured outcome beyond a random same-size neuter; an uncharged membership is an
> analysis view with no consumer, not a region. Anatomical data stays a fitted prior that must beat a shuffled copy
> (G7 T2).

## 4. BUILD PLAN (dependency order; S = small, M = medium)

Each task lists: write set (W), reachable red (R), control that is not the method (C), the A/B owed before any deletion,
and what is deleted (Del). "‖" marks tasks that can run as parallel lanes because their write sets are disjoint.

| T | Task (size) | W | R | C | A/B before deletion | Del |
|---|---|---|---|---|---|---|
| T0 | Baseline capture (S) | `specs/.../evidence/` only | The harness must detect a seed-shift in `_refit` (the s1 same-stage control) | Two identical live runs (nondeterminism baseline) | — | — |
| T1 | `growth/grower.py`: `Grower` + `PerceptProblem` wrapping B1 **byte-identically**; Brain builds `Grower` (M) | `growth/grower.py`, `engine/brain.py` (`_make_neuro` and its readers) | `growth_fingerprint` and trajectory differ from T0 → FAIL. The reversed tie-break must change the fingerprint (existing C6) | `select_block(reverse=True)` | Five-arm state differ vs T0: 0 keys beyond baseline | — |
| T2 | Ledger on THE lake for the Brain-owned grower. **Blocked on O-B** (M) | `grower.py` (Ledger), `substrate/home.py` guard call | A Brain built with `persist=False` must never write a ledger row. A planted blob/rows W divergence is refused at boot | `throwaway_home` isolation run | Fresh-process read-back (P4b honesty guard) | — |
| T3 ‖ | Labeled, ticketed percept admission via `place_labeled` + `require_admissible` (S) | `grower.py` (PerceptProblem admission) | An unlabeled percept unit is refused. The debt tables `KNOWN_UNGATED_*` shrink 4 → 0, and a stale row reds | The gate's own coverage census | Fingerprint unchanged except label fields | The four debt rows |
| T4 ‖ | Sign enforcement on the live path (D C3): sign-constrained readout solve + `_check_unit` at commit/restore (M) | `growth/ng_snn.py` (beta solve), `grown_code.py` hook | R-D4: one wrong-side output is refused | An unconstrained twin on the same journaled stream | Held-out accuracy vs T1, paired seeds. A regression goes to the owner (P4d requires the sign; no silent drop) | — |
| T5 | Propose/commit protocol: candidate births, the first `sleep_save` writer, PENDING restore, cross-problem retention check, D-1 pre-registered (M) | `grower.py`, `engine/brain.py` `_sleep_tick` | A unit committed by its own birth sleep is refused. A restart with PENDING candidates restores them exactly. A commit that breaks `retention_ok` prunes all candidates | Prune-random-instead-of-earned at matched count must lose held-out retention. A no-grace arm | vs T1: held-out accuracy and committed units per seed | — |
| T6 | Fold GrowthLoop: `TaughtProblem` = B4 under `Grower`; port `tests/test_growth_loop.py` reds verbatim (M) | `grower.py`, `growth/growth_loop.py`, tests | Every ported red fires on the merged grower | Scripted learners from `growth_loop.main` | Identical ledger rows on the scripted runs. Percept fingerprint vs T5 unchanged | `GrowthLoop`, `NeurogenesisSelfImprove` (keep `SyntheticPerceptStream` as the harness stimulus, moved) |
| T7 | Retire lifelong consolidation (S; after T1, because it shares `brain.py`) | `engine/brain.py` (`_ll*`), `sleep/lifelong_consolidation.py` | Neuter `_ll`: list every state key and outcome that moves | Two identical runs | Any outcome that moves beyond `_ll_*` keys → port it before deletion | `lifelong_consolidation.py`, `brain._ll*` |
| T8 ‖ | Delete the dead: B10, B13, B14 (S) | the three files' functions | `dormancy_gate` and `import_manifest` stay green. Grep shows 0 callers | — | none needed (not live), recorded | `route_or_grow` path, `GrowableSTDP`, `LaminarLocalReadout.grow` |
| T9 ‖ | Membership benchmark SBM vs Louvain (M; graph-tool extra) | `instruments/unit_organization.py`, optional-extra install | Planted recovery below NMI 0.9 → REFUSED as blind. The null must give one block | G(n,m) null; label shuffle | The benchmark itself decides | The losing method |
| T10 | Membership + region rows on the grower; `check_membership`; charge probe (M; after T5, T9) | `grower.py`, `gates/unit_label_gate.py` | Planted functional split recovered at NMI ≥ 0.9, else REFUSED | Random balanced membership; consumer neutered | REVIEW §6 arms (a)-(e) | Map-label semantics of `region` (renamed `territory`) |
| T11 | POLICIES amendment (owner text) (S; with T10) | `docs/POLICIES.md` | — | — | — | Superseded P4d/P3/P0 sentences |
| T12 | Non-cortex admission. **Blocked on O-D** (M) | `growth/cortical_prior.py` entries, `unit_label_gate.py`, `placement.py` | R-D1 (cp3 #6 replaced, not deleted), R-D2, R-D3, R-D4 | R-D5: transplanted-cortex and shuffled fractions | R-D5 at equal budget; a null → owner | the cp3 #6 test is REPLACED |
| T13 ‖ | Error-placed growth (GNG accumulator, G2 rank 1) as placement's first consumer (S; after T3) | `grower.py` placement call | Error confined to one planted cell: error-placed must solve with fewer units than random | Random placement at equal budget | vs T5 | The port itself, on a null (P8 clause 5) |

Parallel lanes: {T3, T4, T8, T9} after T1 (disjoint write sets); T13 after T3.

**Owner rulings needed:** O-A (GrowingLearner exempt?), O-B (2.12a lift for the Brain-owned ledger), O-C (percept
proposal at sleep k satisfies #3423?), O-D (D's YES-WITH-CONDITIONS on non-cortex admission), and §3's POLICIES text.
Design call D-1 (standing-problem renewal) is pre-registered in T5's evidence before it runs.

## 5. REFUTED-list check

- **T092 grow-on-plateau (deleted on its null).** No plateau-shaped stream is added. The trigger is the incumbent T047
  verdict plus the problem budget plus the certificate. All three predate T092 and survive it. Any later trigger
  proposal (for example, NORACL-style) owes the three debts first:
  - a stated attribution statistic;
  - an effect on the outcome;
  - a stream where growth substitutes for learning.

  T10's charge run inherits the third debt: it is REFUSED if no such segment exists.
- **Placement null (s1, reverted).** Labels are provenance only. Placement charge is claimed only through a consumer
  that reads it (T13, or wiring_prior on taught attachments), measured by the same neuter-and-differ harness (T0). A
  null reverts the consumer, never the provenance record P4d requires.
- **structural_rewiring refusals (twice).** No synapse turnover is built. MSP/DEEP-R waits for a writer that moves
  grown weights across zero, by the module's own criterion (`sleep/structural_rewiring.py:24-31`). T4 holds signs; it is
  not that writer.
- **Also avoided:** criticality-guided pruning (the prune is earned held-out contribution); finite-buffer replay
  (B7's buffer is not ported); the L1b Hebbian input-row rule (grown input rows stay frozen after admission).

## What this design does NOT establish

- No measurement. Nothing was run; every A/B in §4 is owed, and no deletion is licensed before its A/B (P2).
- Not that the merged grower beats either incumbent, that T4's sign enforcement keeps held-out accuracy, or that
  functional membership beats random membership.
- B6-B9 rest on a scope reading (lead ruling 23). If O-A rules prototypes are units, more rows become MERGE.
- Liveness is a static census with spot-checked greps; a dynamically reached consumer would be missed. UNCONFIRMED:
  AffectIntegrator persistence, `time_cells.save()` reaching the lake, `brain._ixn` with `readout_zoo`.
- Not that sleep-k proposal satisfies #3423 for the percept problem (O-C), nor any of O-A..O-D.
- The graph is main `fbb1f38e`; int3 lines were read directly. graph-tool on the owner's Windows venv is unestablished.
