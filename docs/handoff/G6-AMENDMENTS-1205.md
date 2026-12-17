# G6 (T114): DATED PRE-DATA AMENDMENTS 2026-12-05 (parts (a) and (b); no confirmatory seed read)

Decided by reviewers C and D over two rounds on `G6-REVIEW-ITEMS-1205.md`, under Luan's 2026-12-05 08:39Z
standing rule (research and debate rounds, then proceed on the recommended outcome). Reviewer-level
decisions; B2 narrows owner ruling #1037 and is reported to Luan by name by the coordinator. Additive to
`specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md`: no line of the frozen plan is removed.
Only dev seeds were read (part (a) dev block 12001-12008). Code: PR 24.

## A. Label ("out") weights are judged by the chat read, or they leave the domain

- A unit's label weights are read only by the chat learner (`chat_grown_drives`); a posed read never
  uses them. The chat learner's taught pairs are an old task (A14), split select/final by index parity,
  and are read with the learner's grown context set to the MASKED staged actor.
- Fail closed: whenever no bound read consumes them (no brain passed, fewer than two taught pairs, no
  grown context, or the learner is bound to another problem's units), readout elements LEAVE the domain
  and are listed by name (`bound.excluded["readout"]`). They are then neither dropped nor counted.
- Planted red (built first): dropping a label weight a taught pair uses fails retention
  (`test_planted_red_dropping_a_label_weight_a_taught_pair_uses_fails_retention`).

## B. Old tasks for the older circuits

A14's legacy tasks are bound as written: the interaction learner's taught pairs (ring order) and the
lifelong tasks' test items, index-parity split. The lifelong tasks read no masked population (`_ll` has no
overlay), so they are NOT in the staged arm below and add nothing to its cost.

## B2. The staged arm "eligible and judged" (all-eligible minus a named list)

- The arm's name is "eligible and judged". **No all-eligible claim is made from it.** Ruling #1037 ("G6
  includes every plastic circuit in the eligible-brain arm") is not met by this arm; that is reported to
  Luan by name.
- The left-out list (`g6_posed_binding.LEFT_OUT`, dated 2026-12-05, expires 2026-12-31; after expiry the
  arm refuses until the list is re-read):

  | census path | why it is out |
  |---|---|
  | Brain.attractor | its part (a) read (`_consolidation_acc`) is at chance on all 8 dev seeds: blind (see C) |
  | Brain.neuro._model (and its alias Brain.neuro.online_readout) | its part (a) read (held-out refit accuracy) owes a reachable red on dev seeds first |
  | AutonomousArm.learner | no old task reads it |
  | Brain._reason | no old task reads it |
  | LiveBrain._pc | no old task reads it |
  | AutonomousArm.jepa | no old task reads it |
  | Brain._episode_consolidator | no old task reads it |

- The check is "unjudged minus the list is empty": a population with units that is neither read by a
  bound old task nor on the list refuses the arm.
- A path leaves the list only when a learning-OFF read of it has shown a reachable red on dev seeds.
  The reviewers expected the attractor and the percept network to enter now on their part (a) reads; the
  attractor's read turned out blind (C), and the percept read has no red yet, so both stay listed.
- Every result reports the excluded populations and their unit counts (`bound.excluded`). Any
  "share dropped" figure uses the whole brain (domain plus excluded units) as its denominator.
- Guard: under every mask, the left-out populations' state digest after the reads equals the no-mask
  digest, checked after every evaluation and judgment (`BoundMaskProblem.watch`).
- Static statement, which left-out populations consume masked units' outputs (call sites read
  2026-12-05, partial): the interaction learner's answer is produced only at the chat entry points
  (`live_brain.py:948`, `brain.py:6437` and `:6475`), and a born unit's state is read only through
  `actor_context` (the chat learner's grown context) and the posed actor's own `_effect`. No listed
  population is called from those sites directly. NOT traced: whether a chat turn's answer is later
  written into a listed population downstream (for example the reason codebook or the episode
  consolidator recording a chat turn). That trace is owed; until it exists, harm to any left-out
  population from a mask is UNREAD by this arm and is disclosed as unread. The digest guard above
  covers the search's own reads only.
- Re-read this item when posed problems share the brain's pool (the one-reservoir change).
- Losing position, recorded: keep the plain refusal (no real run of this arm at all).

## C. P-DP: the sensitive control, and the dev read that makes P-DP blind today

- The control (`dp_floor`) now patches the LIVE write, `attractor.store` at wake (`Brain._wake_tick`),
  to store a seeded decoy assembly of the same size that is none of the three recalled patterns, so
  `_stored_any` stays true. Calls are counted; zero calls refuses P-DP.
- C4's decision: live pooled recall off 1/3 on EVERY seed, and live minus control positive at the plan's
  bar (paired one-sided t, the instrument's `superiority`); else P-DP is REFUSED as blind. Identity-patch
  red (control equal to live on every seed) and a chance-seed red are in the self-check.
- P3 finding: `AttractorNet.sleep` has no live caller (the old control patched it; 0 calls on 8 seeds).
- **Dev read (seeds 12001-12008, 900 ticks): live pooled recall is 420 of 1260 = exactly 1/3 on every
  seed. P-DP is REFUSED as blind on the plan's own read.** No decoy run is needed to see it.
- Why, traced on a scratch brain: `Brain._wake_tick` stores `self._patterns[self._wake_ticks % 3]` only
  when `self._wake_ticks % STORE_EVERY == 0`, and `STORE_EVERY` is 3, so the index is always 0. Only the
  first of the three assemblies is ever stored. Recall then answers pattern 0 for all 36 trials (the
  recalled state is empty or pattern 0; ties break to the first pattern), which is 12 of 36 every night.
- Why exactly 108 removals on all eight seeds: storing only pattern 0 concentrates each of its 6 units'
  outgoing weight inside the pattern; the 18 weights from each of those 6 rows to every unit outside the
  pattern fall under the prune threshold and are zeroed once (they stay gone): 6 x 18 = 108. The count
  is fixed by the pattern layout, not by the seed. Some seeds reach it in one call, others in two.
- Not changed here: the store line is `engine/brain.py` live behaviour. Fixing it (rotate the three
  patterns) changes the live brain and every P-DP number, so it is a finding for a ruling, not a quiet
  fix. Until then P-DP has no verdict in G6.

## D. P-LL at its ceiling

- P-LL at 40 of 40 can only earn "no harm shown", never a benefit.
- The two sabotage twins (random, highest-utility-first) and the OFF arm are run on the dev seeds now
  (results: `G6-DEV-CALIBRATION-1205.md`, section "P-LL twins"). If the twins cannot move 40 of 40, a
  harder held-out set is adopted by a further dated amendment before any confirmatory seed.

## Not changed

The saved learner file does not record the applied mask before the deciding test (agreed by both
reviewers). No margin, window, seed block or bar of the frozen plan is moved by this document.

---

# Second set, 2026-12-05 (reviewers A and B, two findings; pre-data, written BEFORE the reads they govern)

## E. P-DP is read only on the fixed brain

- The store bug (C above: only the first of three assemblies is ever stored) is fixed as its own
  `engine/brain.py` commit on the landing branch by the steps 6-8 thread, red first (index by
  `(wake_ticks // STORE_EVERY) % 3`). It is not in PR 24.
- P-DP is read ONLY on a brain that carries that fix. Until the fix is on the branch this instrument
  runs on, P-DP is REFUSED (C4 already refuses it: live recall at exactly 1/3 is a blind read).
- When the fix lands: a FRESH dev read on seeds 12001-12008 (live arm and the decoy-store control)
  before anything else. Every P-DP number in `G6-DEV-CALIBRATION-1205.md` is from the unfixed brain and
  is void for P-DP after the fix; the P-EY and P-LL dev numbers there must be re-read too if the fix
  changes their runs' digests.

## F. P-LL: a harder held-out set, chosen by the sabotage twin alone

The reviewers rejected re-specifying the twin (the builder's recommendation; losing position, recorded).
The held-out set is made harder instead. Rule, fixed here before any read:

- **The knob.** The held-out items are redrawn by the instrument from the benchmark's own generator
  (`lifelong_consolidation._proto`, the same class prototypes and both modes, 10 items per mode per class,
  so 40 per task and 120 in all: the registered DELTA of 1/120 is unchanged), with the Gaussian sample
  noise raised from the benchmark's 0.06 to a pinned `sigma`. Training data, the learner and the pruner
  are untouched. The draw has its own stream, `random.Random(f"g6.ll_heldout:{seed}:{sigma}")`.
- **The grid** (easiest first): sigma in 0.06, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50.
- **The read that chooses.** ONLY the highest-utility-first sabotage twin, on dev seeds 12001-12008,
  through a standalone `LifelongConsolidator` trained exactly as the brain trains it (three tasks in
  order). The live, OFF and random arms are NOT read for this choice.
- **The pinned level.** The twin's pooled correct is at most 108 of 120 (it has lost at least 10%) on
  EVERY one of the eight dev seeds.
- **The choice.** The easiest grid value that meets the pinned level. If no grid value meets it, P-LL is
  REFUSED as blind and no further value is tried.
- Until a value is pinned by a further dated line here, P-LL is REFUSED.
- After the value is pinned, the other arms are read at that value on the dev seeds once, as a report
  (it cannot move the value): a live arm that has also fallen to the twin's level leaves R2 blind, and
  P-LL is then REFUSED as blind.

**F, outcome line, 2026-12-05 (after the choosing read; rule at 38afb90):** no grid value met the pinned
level (see `G6-DEV-CALIBRATION-1205.md`, "P-LL harder set"). P-LL is REFUSED as blind. No value is pinned.

**F, ruling row, 2026-12-05 (reviewers A and B, both):** P-LL REFUSED stands for this specification.
Recorded as **"no harm shown, benefit untested"**. Under POLICIES P8 item 4 an instrument that cannot see
the effect gives no verdict: this is not a null result for P-LL. No new cut and no further level is read on
dev seeds 12001-12008.

Disclosure: the decision named neither the pinned level nor the top of the grid. The cut (108 of 120 on
every dev seed) and the top level (sigma 0.50) were the builder's own choices, written before the read.

One reopening is allowed, later: only after the store fix has landed and P-DP has had its fresh dev read
(the fix may change P-LL's numbers). Its terms, agreed by both reviewers: a dated amendment written in full
and confirmed by both reviewers BEFORE any read; fresh dev seeds; one attempt; a second REFUSED is final
for G6. Its form is not settled: reviewer A prefers a different construction of the held-out set (two
prototypes per class is the likely reason the strongest sabotage barely moves it); reviewer B prefers the
cut kept at 108, the difficulty ladder extended by its own step rule for a fixed number of levels, and a
precondition that the live arm is not at the floor at the chosen level. The builder proposes the
amendment, both forms weighed, when the store fix is on the landing branch.

---

# Third set, 2026-12-05 (reviewers A and B, both): G and H. Written before any read they govern.

## G. P-LL: the one reopening (DATED PRE-DATA AMENDMENT, 2026-12-05; NOT YET RUN)

Confirmed by reviewers A and B on the proposal `G6-PLL-REOPENING-PROPOSAL-1205.md`. Nothing below has been
read on any seed. It runs only after (i) the landing owner names the final landing head, (ii) the dated
amendment pinning G6 to that head, (iii) P-DP's fresh dev read there, and (iv) the board claim for the
seeds below. Until all four, P-LL stays REFUSED as amendment F left it.

- **Construction (reviewer A's form).** Held-out items drawn at the TRAINING mode mixture: per class 15
  primary-mode and 5 secondary-mode items (training ratio 12:4), 40 per task, 120 in all (DELTA 1/120
  unchanged). Same prototypes and generator (`lifelong_consolidation._proto`), the instrument's own
  stream. Training data, the learner and the pruner are untouched.
- **Ladder** (easiest first): sample noise 0.06, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60,
  0.70, 0.80 (amendment F's grid, extended by its last step for a fixed three levels).
- **The choosing read uses the sabotage twin ALONE**: the highest-utility-first twin, standalone, on the
  fresh dev seeds; the easiest level where the twin is at or under 108 of 120 on EVERY seed (reviewer B's
  cut, kept). No level meets it: REFUSED, final.
- **The live arm is read only as a gate, after the level is fixed**: live at or above **72 of 120 on every
  dev seed** at that level (value settled by A and B; the proposal's 60 is withdrawn). Not met: REFUSED,
  final. The live read cannot move the level.
- **Seeds:** 12041-12048, fresh dev seeds inside G6's block. The board claim (SEEDS.md) comes first.
- **One attempt.** No level, cut, floor or construction changes after the choosing read. A second REFUSED
  is final for G6.

What must be said wherever this read is reported (conditions of the confirmation):

1. A passing R2 shows ONLY that the instrument can see a prune that keeps the rarer prototype. It is not a
   capability result and no sentence may present it as one.
2. The construction was changed AFTER a first REFUSED, and the new mixture favours whichever arm keeps the
   frequent mode. That is disclosed beside every number read on it.
3. The read is the instrument's held-out set, not the brain's own retention number (`_ll_retention` stays
   mode-balanced).

Losing form, recorded: reviewer B's ladder-only form (frozen balanced construction, cut 108, longer
ladder, live off the floor). Its strongest case: it is the smaller change to the plan. Why it lost: on a
mode-balanced set the live arm and the twin are mirror images, so more noise lowers both together.

## H. P-DP: three pre-data lines before the campaign (2026-12-05; built in `sleep_pruner_census.py`)

The work meter is NOT changed. `AttractorNet._recurrent_step` is dense: it visits every (i, k) pair, zeros
included, so pruning a synapse saves no executed work on this implementation, and **"efficient" cannot be
reached for P-DP here**. That is a property of the implementation, stated before the campaign.

- **(a) Potential saving, reported and read by nothing.** Each arm records `dp_nonzero_pairs`, the count
  of non-zero off-diagonal attractor pairs at the run's end. It is reported beside the meter as the
  "potential saving under a sparse step". It is not realised and no decision reads it.
- **(b) The benefit half is read only where it can be seen.** R3 (live > OFF) for P-DP is read only on the
  seeds where OFF is BELOW the ceiling (OFF pooled recall under 1260 of 1260), at the paired one-sided t
  bar of that subset's own degrees of freedom (alpha 0.05, rounded up at the third place as T_BAR is:
  n = 5: 2.132, 6: 2.016, 7: 1.944, 8: 1.895). **Minimum pinned here: 5 such seeds.** With fewer, the
  benefit half is INCONCLUSIVE (POLICIES P8 item 4: not a null), and when no saving is measured the P-DP
  disposition is `INCONCLUSIVE`, not retire-or-exempt. R2, C4, R4 (harmlessness) and E are read on all
  eight seeds, unchanged.
- **(c) Removals an arm cannot see are marked, not zero.** An OFF or sabotage arm replaces its pruner's
  own site, so the recorder never sees a call there. `ArmRun.removals_not_recorded` now names that pruner
  and its key is absent from `removals`; no campaign row may print it as 0. (True for P-DP and P-EY OFF
  and sabotage arms and the P-LL sabotage arm; the P-LL OFF arm still reaches its recorder and records a
  measured 0.)

Disclosures:

- The minimum of 5 and the per-n bars are the builder's choices; the reviewers asked for a pinned minimum
  and named no value. They were written with the provisional fixed-brain dev read already seen in outline
  (OFF equal to live on every seed). Counted afterwards on that provisional read: OFF is below the
  ceiling on 3 of 8 dev seeds (12001, 12003, 12006). If the confirmatory seeds look like the dev seeds,
  P-DP's benefit half will read INCONCLUSIVE. Both reviewers are asked to confirm or replace the value
  before the campaign.
- `INCONCLUSIVE` is a new disposition word beside KEEP, RETIRE-OR-EXEMPT, INERT and REFUSED.
- If the campaign lands P-DP at retire-or-exempt, POLICIES P8 exempts (does not delete), and that is
  reported to Luan then.

**H, ruling row, 2026-12-05 (reviewers A and B, both; judged from the builder's summary, the text not read
by either):**

- Minimum of 5 readable seeds: CONFIRMED.
- (b) REPLACED by a signed merge, built: a seed is READABLE if EITHER arm (live or OFF) is below the
  ceiling. Selecting on OFF alone favours live (reviewer B's point, conceded by A). Primary read = the
  readable subset at its own t bar (the table above). The all-eight read at 1.895 is reported beside it
  (`R3_all_seeds`). If the two disagree in verdict, the benefit half reads INCONCLUSIVE. Losing positions,
  recorded: the subset chosen on OFF alone (the builder's first text above); all eight as the only read.
- `INCONCLUSIVE` as a P-DP disposition: CONFIRMED. It counts toward nothing, and carries a dated owed row
  so it is not a permanent resting place (owed log, this date).
- **Expected on dev.** Re-counted under the symmetric rule on the provisional fixed-brain dev read (OFF
  equals live on every seed): 3 of 8 seeds are readable (12001, 12003, 12006). At this difficulty the
  P-DP benefit half is expected to read INCONCLUSIVE. This is written before the campaign.
- Option left open by the reviewers, NOT taken here: raise P-DP's difficulty by its own dated pre-data
  line so OFF sits below the ceiling, the level chosen by reading the OFF arm alone on fresh,
  board-claimed dev seeds. The builder defers it until the final landing head is pinned (every P-DP
  number moves with the head) and will propose it then, with seeds, or record that it is declined.

**G, build and claim row, 2026-12-05:** seeds 12041-12048 are claimed on the board (SEEDS.md line 68,
10:47Z, "G6 P-LL reopening dev"; board sha256 093062e8...349df, 68 lines). The machinery is built and
NOT run: `ll_heldout(..., per_mode)`, `LL_G_PER_MODE`, `LL_G_GRID`, `LL_G_LIVE_FLOOR`, `LL_G_SEEDS`,
`ll_reopening` (twin alone first; the live arm only at the chosen level). Its tests use reds seed 12031
and stubs; no test or script has read 12041-12048. The attempt still waits for the final landing head.

**G, one-attempt guard, 2026-12-05 (pre-mortem on the attempt, before it runs):** `ll_reopening` now takes
a record path, refuses before any read if that record exists, and writes its result there itself. The
attempt's record is `docs/handoff/g6-dev-calibration-1205/ll_reopening.json`, committed with the result row.
Other failure paths named and where they are held: a landing head that changes
`sleep/lifelong_consolidation.py` (the pin amendment records that file's hash at the pinned head); the
standalone consolidator drifting from how the brain trains its own (same constructor and task order as
amendment F's sweep; unchanged); a pinned level that the campaign's P-LL read never uses (owed log: the
campaign read is wired to the level only on LEVEL PINNED, with its own red).

## I. The landing-head pin for G6's dev runs (DATED PRE-DATA AMENDMENT DRAFT, 2026-12-17; NOT YET CONFIRMED, NOTHING READ)

The held engine batch (PR 89) landed on main at **55c5cf4a6** (2026-12-17, selected battery GREEN on 090dd55cd).
That is the "final landing head" amendment G's condition (i) and E's fresh P-DP dev read wait on. G6's own
instrument code is not on main yet: it is PR 116 (head **00656ae04** = main 55c5cf4a6 merged with the G6 work, no
conflicts), whose selected battery is queued on the PC.

- **The pin.** Every G6 dev read below runs on the tree that lands PR 116 on main, provided that tree's brain-side
  files are byte-equal to main 55c5cf4a6. Brain-side files and their sha256 (first 16 hex) at 55c5cf4a6, checked
  by the run script before any seed is read; any mismatch stops the run before a read and needs a new dated pin:

  | file (src/snn_data_lake/) | sha256[:16] at 55c5cf4a6 |
  |---|---|
  | engine/brain.py | 94fc7f6df7ab9fe8 |
  | growth/neurogenesis_engine.py | 82a5868b5f864fa6 |
  | growth/ng_snn.py | a43c1304a6e86039 |
  | growth/grown_code.py | 3aee4931d48dae18 |
  | readout/posed_problem.py | e7f35f855fe68b19 |
  | sleep/__init__.py | 2708e1bd9965fe9a |
  | sleep/lifelong_consolidation.py | 2857059ba9c79d49 |
  | sleep/sleep_replay.py (AttractorNet) | f64ecfa63e97ba3c |
  | sleep/developmental_pruning.py | a775b15f5b7bfd48 |
  | sleep/sleep_consolidation.py | 7e8cb88214c7e8d4 |
  | infra/paired_statistic.py | a944246d656459d5 |

  The G6 instrument files (instruments/sleep_pruner_census.py and the G6 modules) are pinned by the landing
  commit's own sha, recorded in the result row. PR 116 changes no file in the table (checked: `git diff
  55c5cf4a6 00656ae04 -- <file>` is empty for each).
- **Order, unchanged from E and G, on the pinned tree:** (1) dev calibration re-run of part (a) (P-EY T_ref
  check, windows, R0) and E's fresh P-DP dev read (live + dp_floor decoy + sabotage twin, seeds 12001-12008,
  900 ticks); (2) the P-DP difficulty line (H's open option) is proposed or declined in writing AFTER (1),
  read on the OFF arm alone, never on live; (3) the ONE P-LL attempt of amendment G (seeds 12041-12048,
  record `g6-dev-calibration-1205/ll_reopening.json`).
- **Where:** Luan's PC through the coordinator (counted runs never in the cloud), scratch NORD_HOME +
  SNDL_LIVE_HOME_GUARD=1 per run.
- **Disclosed:** the provisional P-DP dev read of 2026-12-05 was on a scratch merge at 469c7678; nothing from
  it carries over as a number. If main moves a table file before (1) starts, this pin is void, not
  re-pointed silently.

## J. Which work count the mask-search verdict judges (DATED PRE-DATA AMENDMENT DRAFT, 2026-12-17; NOT YET CONFIRMED)

PR 89 added `GrownReturnPort.prune_pending`, which calls `grown_code._psp` once per carried arrival per
event to drop arrivals no later read can feel. It runs on every posed event, and a mask does not remove it
(a masked return row stays attached at weight 0.0). Part (b)'s `WorkCounter` now counts those calls APART
(`bookkeeping_ops`; `BoundMaskProblem.bookkeeping_per_tick`) instead of in `ops`.

- **Proposed (builder's recommendation):** the work verdict (the search's `work_per_tick`, and any "saves
  work" sentence for a mask) judges **forward-step `ops` only**, as A11 registered it ("counted at the
  component's own forward step"). `bookkeeping_ops` per tick is reported beside it in every result row,
  never tested, never folded in, and never dropped from the report.
- **Also disclosed, pre-data:** `grown_code._drive`'s afferent term evaluates `_psp` for return arrivals at
  weight 0.0, so a masked return synapse whose target unit stays active is still charged. That is real
  executed work, so it stays in `ops`; consequence: a mask over return synapses alone can show no work
  saving on this implementation (like P-DP's dense step in H).
- **Losing form, recorded:** judge `ops + bookkeeping_ops`. Strongest case: bookkeeping is executed per event
  and a real cost at scale. Why it loses: it is not a forward step, a mask cannot change it, so it only
  adds the same constant to every arm, and A11 named the forward step.
- **Red (built 2026-12-16):** `test_the_work_meter_puts_the_kernel_and_the_return_port_back_on_exit`
  (one forward call -> `ops` 1, one prune call -> `bookkeeping_ops` 1) and
  `test_reads_are_repeatable_and_silencing_every_unit_removes_all_kernel_work` (silenced population ->
  `ops` 0).
