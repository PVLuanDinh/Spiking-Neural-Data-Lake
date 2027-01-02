# G6 battery-owed log

Luan, 2026-12-05: "I don't want any battery test for now, run the full SNDL Engine build and log each part to
do a final full battery". Each line is a part built WITHOUT the operator battery. The final battery must cover
every line before anything here heads for main. Cloud checks that DID run are noted beside each line; they are
not the battery.

| part | commit | battery owed | cloud checks run |
|---|---|---|---|
| (b) mask binding, campaign_b, A13 median; (a) campaign_a + dp_floor liveness | a51673a | full pytest (both passes), run_selfchecks.py, every lint-job gate, ruff | G6 + governance tests, gates except p5b/native_ratchet (red on base) |
| dormancy EXEMPT row + gradient-claim declaration for g6_mask_binding | b65479c | dormancy_gate, gradient_claim_gate in the battery | both gates green |
| seam to (d): prepared_row, MaskedNetwork, save_winner, C18 on the planted population | 165f189 | full pytest, run_selfchecks.py | G6 tests incl. test_g6_p4.py |
| (a) dev_calibration reader (reads dev runs; moves no margin) | 87f5b7d | full pytest, run_selfchecks.py | none |
| A6 legacy adapters (g6_legacy_adapters.py: whole-unit reversible overlays, 8 populations + 2 aliases; Luan's Dec 5 ruling) and their use in BoundMaskProblem reads/cost; dormancy EXEMPT row, REGIONS, run_selfchecks | eadb66d | full pytest, run_selfchecks.py, dormancy_gate, gradient_claim_gate, ruff | tests/test_g6_legacy_adapters.py + test_g6_mask_binding.py (36 pass, incl. a real scratch brain), both self-checks, dormancy gate, ruff |
| real reader/refit binding (g6_posed_binding.py: PosedReader over staged PosedActor copies, one teaching pass with the brain's own rule, old tasks = the other posed problems); reader contract now snapshot(population)/restore(population, state); apply_mask names masked returns; gradient-claim declarations for two adapter helpers (missed at eadb66d) | 550fb3b | full pytest, run_selfchecks.py, dormancy_gate, gradient_claim_gate, ruff | 240 G6 tests (posed binding, mask binding, legacy adapters, test_g6_p4), dormancy + gradient-claim gates, ruff |
| registry-wide posed carrier (every problem's born units maskable; old problems read on their own masked staged actor); A14 legacy old tasks (taught pairs, lifelong tasks, index-parity split) and `eligible_bound`, refused while a legacy population with units has no bound old task | 55785c6 | full pytest, run_selfchecks.py, lint gates, ruff | 46 G6 tests, dormancy + gradient-claim gates, ruff |
| taught-pair old-task read through the MASKED grown context (`_legacy_read`: the chat learner's drives add the grown units' out weights, so a dropped readout element is judged); `posed_bound(..., brain=)` | 68a8936 | full pytest, run_selfchecks.py, lint gates, ruff | 11 posed-binding tests, gradient-claim gate, ruff |
| restore-checkpoint cursor producer (`g6_mask_binding.r2_cursor`, `MaskedNetwork.checkpoint(learner_checkpoint)`): reads the cursor the r2.v1 learner file already saves; no brain.py change, no saved-file change | 93d1bc9 | full pytest, run_selfchecks.py, lint gates, ruff | tests/test_g6_mask_binding.py (30 pass), gradient-claim gate, ruff |
| reviewer decisions of 2026-12-05 (G6-AMENDMENTS-1205.md): A readout elements leave the domain when unread + planted red; B2 staged arm `eligible_judged_bound` (LEFT_OUT list, expiry, `watch` digest guard, `excluded` report; replaces `eligible_bound`); C `dp_floor` re-specified as a counted decoy `attractor.store`, C4 decision = live off 1/3 and live > control, identity-patch and chance reds; dev_calibration reports live P-DP recall | e8e8a86 | full pytest, run_selfchecks.py, lint gates, ruff | G6 tests (posed binding, mask binding, legacy adapters, campaign_a, sleep_pruner_census non-timing), census self-check, dormancy + gradient-claim gates, ruff |
| amendment F in code: `ll_heldout`, `ll_twin_sweep`, `choose_ll_sigma`, `LL_SIGMA = None` (P-LL refused by name in `campaign_a`) | 98ed3e5 | full pytest, run_selfchecks.py, lint gates, ruff | tests/test_g6_campaign_a.py + test_sleep_pruner_census.py (non-timing), census self-check, gradient-claim gate, ruff |

## Known gaps carried with these parts (not battery items)

- A dropped legacy unit's executed-work saving is NOT metered (A11 forbids a proxy; the census meters count
  loop bounds, which zeros do not shrink). `BoundMaskProblem.unmetered_legacy` discloses the paths; a net
  savings claim over legacy units needs its own meter first.
- Lazily built populations (NGSNN before its first refit; PC and JEPA before the first tick) are zero-unit
  overlays on a fresh brain. Adapters are built per search instance on a warmed brain.
- FINDING (real posed read path, read 2026-12-05): `PosedActor._effect` never reads a unit's `out` weights
  (only the Brain chat path does, `chat_grown_drives`), so on a posed problem every "readout" element is
  free to drop: the search will always remove them, and only a chat-path read could object. Needs a
  reviewer read before a deciding run (is a chat-path retention read owed, or are readout elements out of
  the solved-problem domain?).
- FINDING: a posed read touches no legacy population (each actor owns its pool and reader), and each
  problem has its own actor, so old-posed-problem retention is the same for every mask. A14's legacy tasks
  (the interaction learner's taught pairs, P-LL's tasks; held-out items split by index parity) are bound in
  `g6_legacy_adapters.legacy_tasks`. Only the interaction learner has a task that reads it (JUDGED_BY); the
  attractor, percept network, arm prototypes, reason codebook, PC, JEPA and episode consolidator have NO old
  task, so `eligible_bound` REFUSES on any real brain where they hold units. Which reads judge them is
  item B of G6-REVIEW-ITEMS-1205.md.
- A real-population search needs a posed population that has SOLVED its problem (G2 repair + G3 growth
  output). The posed-binding tests use an untaught population: mechanics only, no verdict.
- PR 26 follow-ups, read 2026-12-05. (1) The stale dormancy EXEMPT rows are already retired on PR 26's head
  (5bc770d, Dec 4); the dormancy gate is green here. (2) `sleep_mask_apply`'s docstring still says no
  producer writes the checkpoint cursor: `r2_cursor` now reads it from the saved learner file; the
  docstring is PR 26's text and was left alone. (3) Still owed there: the r2.v1 checkpoint carrying
  `applied_mask_digest` (D21; the X1 ruling keeps r2.v1 and does not discharge it) and the brain's sleep
  path applying a mask at all. Both are P4 wiring in brain.py, change the live brain's saved learner file
  (the boot loader refuses any key set but its exact five), and wait on the deciding read.

- OWED, closed masks (rule signed by reviewers C and D for the grown-cascade build, draft PR 45, relayed
  2026-12-05): "A measurement mask on a copy may silence a unit only together with all of its active
  descendants (readers, their readers, and so on). Its result is attributed to that subtree, and the
  subtree size is reported with it. A search proposes only such closed masks. A saved mask must be a
  closed set and is applied leaf first inside one transaction. A subtree result never licenses a durable
  silencing of the root alone, and no claim credits the root alone." G6's sites: the search's mask
  application (`joint_mask_search`'s arms through `g6_mask_binding.apply_mask`) and `save_winner`. No
  linked unit can be admitted today, so a closed mask equals a plain mask and no current result changes.
  NOT built: to be built when PR 45's rule reaches this branch's base, as one commit that carries a red
  for each site and flips G6's row in PR 45's SILENCING_SITES table to "enforces".

- OWED (amendments G and H, `G6-AMENDMENTS-1205.md`, third set). H is built: `ArmRun.dp_nonzero_pairs`,
  `ArmRun.removals_not_recorded`, the P-DP benefit half read on below-ceiling seeds (`DP_BENEFIT_MIN` 5,
  `T_BAR_BY_N`), disposition `INCONCLUSIVE`; tests in tests/test_g6_campaign_a.py. Both new ArmRun fields
  enter the run digest, so digests differ from any earlier saved run. Owed: reviewers' confirmation of
  the minimum 5 and the per-n bars; one real 900-tick arm on the pinned head to see both fields filled.
  G is now built and NOT run (`ll_reopening`; seeds claimed, SEEDS.md line 68); the one attempt waits for
  the final landing head. Owed with it: the result row in the amendments file, and LL_SIGMA / the
  campaign's P-LL held-out read wired to the pinned level only if the outcome is LEVEL PINNED.

- OWED, dated 2026-12-05 (amendment H ruling row). The readable-seed rule is the reviewers' merge (either
  arm below the ceiling; subset primary, all-eight beside it, disagreement = INCONCLUSIVE). If the
  campaign reads P-DP `INCONCLUSIVE`, that is not a resting place: owed then, by 2027-02-28 (was 2026-12-31; A+B 2026-12-23), either a
  dated pre-data line raising P-DP's difficulty (level chosen on the OFF arm alone, fresh claimed dev
  seeds) and a re-read, or a recorded decision by both reviewers to leave it. The builder proposes the
  difficulty line once the landing head is pinned.

- RULING X (2026-12-06, reviewers A+B; binding note in g6-sleep-durable-memory.md, same date). PR 24 now
  merges PR 23 at b79cb56f (needs H's posed_problem). Built: joint_mask_search's judged reads
  (validation + future) and g6_posed_binding's staged reads are read_v 2 cold reads; teach stays
  carried; G3's door-census pin for joint_mask_search removed (4 -> 0) on this branch. G6 posed binding
  ported to the merged actor API (PosedActor needs reservoir_of; port weights set in place; bind now
  refuses non-production arms, so the arm test uses RSTDP_D). Passing: the 14 G6/GAP7 mask-search test
  files in both passes, the door censuses, gradient-claim gate. OWED / RED on the merge only: dormancy
  gate calls PR 23's `column_batch` EXEMPT row stale (green on b79cb56f alone and on PR 24 alone): a
  compose interaction between PR 23 and PR 26/PR 24, the row is G3's to retire or keep; not touched here.
  FIXED 2026-12-06 (G3's ruling): PR 23 retired that row at 0d05894e (one-grower T6b, brain -> grower ->
  column_batch is the live batch_size site); PR 24 carried it from b79cb56f. Row deleted here; gate green.

## After the stacks are composed (coordinator's merge map, ENGINE-BATTERY-OWED.md section 2i)

PR 24 touches none of the heavy-overlap files (brain.py, neurogenesis_engine, interaction_learning, binlog,
learner_events, doc_reader_map). Its only shared file is gates/dormancy_gate.py (EXEMPT rows; also PR 23)
plus `__init__.py` REGIONS and run_selfchecks.py (list entries). These tests must pass after the compose:
tests/test_g6_mask_binding.py, tests/test_g6_legacy_adapters.py, tests/test_g6_posed_binding.py,
tests/test_g6_campaign_a.py,
tests/test_g6_p4.py (PR 26), tests/test_joint_mask_search.py, tests/test_sleep_pruner_census.py, and the
dormancy / gradient-claim gate tests. test_g6_legacy_adapters reads live attribute names on the brain
(brain._ixn, neuro._model W/b/beta/_batch_beta, attractor.W, arm.learner.prototypes, _reason.codebook,
_pc w1/w2, arm.jepa, _episode_consolidator W/_mask): a rename in the compose turns it red by design.

## Carried onto the held batch (PR 89 bf01e2b4f), 2026-12-16 (branch claude/project-thread-jfwspi)

PRs 26 and 24 merged onto PR 89's head (conflicts: `interaction_learning.hydrate` keeps PR 89's
bounded-boot body, `check_cursor` is the one cursor check with `orders` keyword-required, None only in
hydrate; dormancy EXEMPT rows from both sides). Lenses A (design) and B (code-as-built), Opus, 2026-12-16:
A CONFIRM WITH CHANGES, B CONFIRM; changes folded:

- O1 events half built: `g6_mask_binding.r2_events(saved)` reads the brain's own lake with the boot's strict
  verifying reader at the saved cursor and refuses a saved `prefix_digest` that does not cover it. With
  `r2_cursor` this is the restore-checkpoint producer the deciding run needs. Red on a real scratch brain
  (`test_o1_...`: forged digest refused, cursor past the lake refused). Still P4 wiring after the deciding
  read (unchanged): r2.v1 carrying `applied_mask_digest`, the sleep path applying a mask.
- Work meter: PR 89's `GrownReturnPort.prune_pending` calls `_psp` per event as bookkeeping. `WorkCounter`
  counts it APART (`bookkeeping_ops`, `BoundMaskProblem.bookkeeping_per_tick`), never dropped. OWED to the
  reviewers before any deciding read: a dated pre-data amendment naming which count the work verdict
  judges (forward-step `ops`, as pre-registered, is the builder's recommendation; lens A asked that it be
  written, not assumed). Also disclosed: `_drive` charges return arrivals at weight 0.0, so a
  return-synapse mask can show no work saving.
- Closed-mask rule: PR 45's `SILENCING_SITES` is on the base now; G6's two sites are listed there as
  NOT enforcing (`g6_mask_binding.py::apply_mask`, `::save_winner`), so the table fails closed for them.
  The enforcing build (subtree masks, one red per site, flip both rows) is OWED now, before any linked
  unit is admitted; no linked unit can be admitted today.
- Posed-binding fixture carries `"trace": "per_event"` as every live bind does since eligibility row r1.

## Closed-mask enforcing build (2026-12-17)

Built: `g6_mask_binding.check_closed` (a unit goes off only with every ACTIVE descendant, each in the
domain and off; refused by name otherwise; returns {root: subtree size} for attribution) and `subtree`.
`apply_mask` and `save_winner` both call it (`save_winner` before the transaction opens, so an open winner
writes no row; the masked carrier is one swap, so leaf-first holds by construction). Their
`SILENCING_SITES` rows are flipped to True in the same commit, with reds
`test_closed_mask_rule_apply_mask_refuses_a_root_off_with_its_active_reader_on`,
`test_closed_mask_rule_a_reader_outside_the_domain_keeps_its_root_on`,
`test_closed_mask_rule_save_winner_refuses_an_open_winner_before_any_row`. No linked unit is admitted today,
so every current mask is closed and no result changes. Still open in the table (not G6's two rows):
`joint_mask_search.py::_masked` (the search proposing only closed masks: refuse vs project-to-closure is a
design choice for reviewers), `candidate_lifecycle.silence_units`, `growth_campaign.MASKED`, the T6c
taught-trial retire.

- OWED, dated 2026-12-26, due 2027-02-28 (amendment L; replaces the difficulty line in the 2026-12-05 row above,
  which is DECLINED). If the counted read leaves P-DP `INCONCLUSIVE`, its benefit needs a new task with its own
  plan and seeds: recall that is below the ceiling WITHOUT pruning, on readings taken after removals have
  started, shown on the OFF arm first (for example overlapping or more patterns). Or the saving itself, once the
  recurrent step is sparse (228 of 552 pairs are non-zero at the end of the dev runs).
  TRIGGERED 2026-12-26: the counted read left P-DP `INCONCLUSIVE` with 0 of 8 readable seeds (5 needed). More seeds
  at this cue do not help, because recall is at its ceiling once the pruner acts; the new task sets its own count.

## Built 2026-12-28 (branch claude/g6-next-1228, stacked on PR 200; no G6 deciding seed read)

- **The declared-purpose guard on `future_d`** (owed since 2026-12-23): `Problem.construction_episodes(..., purpose=)`
  needs `construction_check` or `g6d_resolve`; the check sits in `_items`, so the private routes meet it too. The raw
  partition functions cannot ask why, so a test lists who calls them. It is its own commit and must not enter the
  growth confirmation's tree.
- **(d)'s re-solve**: `g6_mask_binding.resolve_saved` and `decide_d`. Once per seed and arm, with the row written before
  the read. It refuses an unjudged, uncommitted or changed network and the spent seeds 9900-9907. Tested on the planted
  population with a real new process (12301), and C14's red: a save without its feed synapses does not re-solve
  (12331).
- **Still owed for (d):** the posed actors' own save path (the sleep path applying a mask, P4 wiring after the deciding
  read), then the same read on G3's solved populations.
- **CLOSED ON THIS WORKLOAD 2027-01-02 (was owed 2026-12-28, due 2027-02-28; P-EY, the growth engine's own pruner).** P-EY is
  `INCONCLUSIVE`: harm not measured, on either machine. Measured in the cloud on Linux (`freeze-4-cloud.json`; the live
  brain runs on the PC): SD of live minus OFF 2.9 percentage points, 6,306 seeds needed. That count comes from a
  margin of 1 item in 1,111, so this measure cannot answer the question at any size we would run, and repeating
  it is not the way forward. On two of four spent seeds, the choice of machine alone moved the score by about 3
  points, as much as this SD. The twin could not be matched on 12001 (1 cut short) and 12004 (2 short), each time
  because the growth gate was shut there. Limit: P-EY's count leaves out the cuts made when a unit is committed,
  which are on in every arm.
  What was owed: another measure with its own text, margin and seeds, and before it A's and B's rule for a twin that
  cannot match live's cuts, tried on exposed seeds outside 12001-12008. It counts toward nothing until then.
  **How it closed (reviewers A and B, jointly, 2027-01-02): P-EY: INCONCLUSIVE, closed on this workload. Harm not
  measured.** That text and rule exist (`G6-PEY-MEASURE-PREREG-DRAFT-0102.md`), and its practice's signed gate did not open:
  the grown model answers 8.0 points worse than "same category again" (87.0 against 95.1 of 100 wake rows, behind on 16 of
  16 seeds), and 976 seeds would be needed (cap 300). "Same again" misses only 326 of 6,636 rows, so no model could gain
  more than 4.9 points here. No third measure on this workload. This does not tick G6.
  - **Pruning stays on** because it is the incumbent; switching it off would be a change with no evidence either.
  - **As shipped, a cut is not checked against earlier correct answers** (that check needs `full_history`, which is off);
    harm to them is not measured either.
    Switching `full_history` on is no ready fix: see the dated line at the end of `FULL-HISTORY-REFIT-BUILD-1211.md` (PR 367).
  - **It opens again** when growth on the living brain is prepared: before the owner is asked, the planned short life with
    growth open prints `live_correct`, `live_persist` and the commonest category so far. The first two start at zero with
    each program start, so that life is one session or its counts are added up. Ahead of both guesses by 1.67 points or
    more: the text above is used there. If not, the owner's card says that the percept grower does worse than "same as
    before", that its pruning is unmeasured, and that a cut is not checked against earlier answers. A and B then choose
    pruning on or off for that life on purpose.
  - **Last day 2027-05-31.** If growth was not opened by then, A and B decide on the percept grower and its pruner together.
  - The instrument and its tests are not on main: no run needs them. They are at 59907117c (PR 369).
