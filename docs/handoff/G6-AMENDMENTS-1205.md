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
  consolidator recording a chat turn). That trace is owed (done 2026-12-24, below); harm to any left-out
  population from a mask is UNREAD by this arm and is disclosed as unread. The digest guard above
  covers the search's own reads only.
- Re-read this item when posed problems share the brain's pool (the one-reservoir change).
- Losing position, recorded: keep the plain refusal (no real run of this arm at all).

- **Re-read, dated 2026-12-23 (pre-data; proposed by the builder, for reviewers A+B):** the list's date moves
  from 2026-12-31 to **2027-02-28**, because the arm cannot run before the re-pin, the pinned dev reads and G3's
  solved population. All seven entries stay out; one reason changed:
  - Brain.attractor: "at chance, blind" is OUT OF DATE. The store fix is on main, and the provisional dev read at
    469c7678 had live recall at 1236-1260 of 1260 and the decoy control at 419-700 on all 8 seeds. It stays out
    because that read was provisional (the pinned P-DP read is owed) and because no old task binds it.
  - Brain.neuro._model: holds. No dev record of its `ey_sabotage` or `ey_neuter` arm exists, so no red is shown.
  - The other five: hold. `legacy_tasks` still binds only the taught pairs and the lifelong tasks.
  - NEW population: `Brain._grid_held` (PR 108) is neither judged nor listed. It has units only after a grid task
    is answered with carry; such a brain is refused by name. It is deliberately not added here.
  - The list is re-read again after the pinned P-DP dev read and before the counted read, whatever the date.

- **The date lapses on purpose, dated 2027-01-01 (pre-data; reviewers A and B: yes, jointly):** `LEFT_OUT_EXPIRES`
  stays 2027-02-28 and gets no new date. From 2027-03-01 the arm "eligible and judged" refuses, and that refusal is
  MEANT: nobody repairs it with a new date. The arm runs only in the deciding read, which waits for G3's solved
  population, and a later date would let it run on the reading of 2026-12-26. Before part (b)'s pin the G6 thread
  reads the list again on the code to be pinned (every population, its reason, any new one), A and B sign it, and the
  new date goes in with that pin. No battery turns red: the three tests that call the arm pass their own day.

- **The owed chat-answer trace, dated 2026-12-24 (pre-data; scratch brains at 9c66f93b5, no G6 seed; reviewer B's
  edits folded):** no left-out population moved when every answer changed. By reading, the interaction learner's
  answer goes to the reply text and to `Brain._route_pending` (one pending interpretation, used by the next typed
  turn) and nowhere else; the episodes the consolidator stores, and reloads from the lake at a restart, are built
  from tick state. By test (`g6-chat-answer-trace-1224/`: seed 99001, 300 ticks, 12 nights, persist on,
  learned-route confirmations included): with every answer the learner gave replaced by a wrong label and its
  weights zeroed at each wake, the state digests of all seven populations equal the unchanged run's at every
  25-tick reading, while the routes and the learner's own digest differ. A repeat run is equal, and an answer
  planted into the consolidator is seen at the first reading. So the "harm UNREAD" disclosure above is narrowed
  by one path only: a changed chat answer did not reach a listed population on this trace.
  - Limits: one seed; no restart inside the test; no confirmed SAFETY route in either arm; no posed problem and
    no grown unit in the brain, so NO MASK was applied. Posed answers were not traced. Harm by that path, or by
    any other, stays UNREAD. No arm command was typed (commands are read from the typed text, never from the
    learned answer, and a confirmed route runs with `human=False`, which cannot move the arm).
  - The turn count was NOT equal: 95 turns unchanged, 103 with wrong answers, because the answer decides whether
    the brain asks "Did you mean", which adds a yes/no turn. Those extra turns moved nothing. Dropping the
    teaching and the typed lines together moves five of the seven (not the attractor or the reason codebook);
    the test does not separate the two.
  - Equal turns are not enforced anywhere. Part (b) as built has no typed turns, ticks or sleep and checks the
    seven digests after every read, so it does not need them. Any later arm with chat needs one fixed list of
    turns, sent by position whatever the reply, its sha in each record, and a refusal when the shas differ.
  - The downstream trace named above was not done in this re-read. CLOSED 2026-12-24: done, see the dated trace above.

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

## I. The landing-head pin for G6's dev runs (DATED PRE-DATA AMENDMENT, 2026-12-17; r4 after reviewers A+B rounds 1-3; NOTHING READ)

The held engine batch (PR 89) landed on main at **55c5cf4a6778e9bfeae929f4bb16ec649b83e2b3** (2026-12-17,
selected battery GREEN on 090dd55cd). That is the "final landing head" E's fresh P-DP dev read and amendment
G's condition (i) wait on. G6's instrument code lands with PR 116 (main 55c5cf4a6 + the G6 work).

- **The pin is the whole tree, enforced in code** (`sleep_pruner_census.landing_pin`, reds in
  tests/test_g6_campaign_a.py). Pinned paths: `src/`, `tools/determinism_baseline.json`, `native/sndl-core`,
  `native/sndl-python`, `native/Cargo.toml`, `native/Cargo.lock`, `rust-toolchain.toml`. The working tree must
  equal 55c5cf4a6 there: staged, unstaged, deleted, renamed, untracked and git-ignored source files all count,
  and an assume-unchanged or skip-worktree entry refuses. Two kinds of file differ from the pin, and only these:
  - **Floating, then frozen:** the G6 instrument allowlist (`instruments/sleep_pruner_census.py`,
    `instruments/g6_*.py`, `instruments/sleep_mask_apply.py`, `instruments/joint_mask_search.py`,
    `instruments/sleep_plasticity_ab.py`), digested from disk (untracked files included) as `instrument_digest`.
  - **Pinned to their reviewed blob** (`PIN_BLOBS`, git blob at PR 116's reviewed head): PR 116's
    behaviour-neutral brain-side edits, `readout/interaction_learning.py` (`event_order` public with the
    `_event_order` alias kept; `check_cursor`, the one cursor check, same refusals), `substrate/learner_events.py`
    (a lazy module `__getattr__` re-export), `growth/grown_cascade.py` (two SILENCING_SITES rows, read only by
    `check_wiring` for linked units, none admitted), `gates/dormancy_gate.py` (EXEMPT rows), `__init__.py`
    (REGIONS rows), `gates/unit_label_gate.py` (one KNOWN_LABEL_READERS row; a gate, read by no run). Any other content in them refuses. Evidence they are neutral (reviewer B, 2026-12-17): the
    same census module over src at 55c5cf4a6 and at PR 116's head, seed 99001 (outside G6's block), 150 ticks:
    identical ArmRun digest, work, nights and refits. Supporting, not a proof.
  - The native extension (git-ignored) must hash to its sidecar's `pyd_sha256`, be the only `_native*` extension
    in the package, and be the file this interpreter imports (`importlib` origin); otherwise it refuses.
  - Git name listings use `-z`; `instrument_digest` folds CRLF to LF so a Windows checkout digests the same.
  - **Out of scope, stated:** bytecode caches (`__pycache__`) and interpreter-wide hooks (`sitecustomize`,
    `.pth` files) are not pinned; the PC runs from its own venv outside the tree, as for every battery.
- **The freeze (before data).** Before (1a), the PC runs `--write-freeze FREEZE` on the run tree and the freeze
  file is committed beside this section as a dated line. `--write-freeze` recomputes the build fingerprint from
  the PC's toolchain (`native_build.build_fp`, run as a separate process so the dormancy gate's `native_build` row stays true) and refuses unless it equals the sidecar's; the freeze is
  per-machine (the PC's). It holds `pin`, `instrument_digest`, `build_fp`,
  `pyd_sha256` (and records `head`, which is not compared: result commits move HEAD). Every dev read runs
  `--pinned FREEZE` (or `--ll-reopening FREEZE`); the CLI refuses before any seed is admitted if the tree fails
  the pin or differs from the freeze in any of those four. Each result carries the `landing_pin` record (pin,
  head, digest, build, Python, torch, machine). A G6-block seed without `--pinned` refuses unless
  `--unpinned-dev` is given, and such a record carries `"landing_pin": "UNPINNED"`: **any (1a)-(3) record without
  a pinned `landing_pin` is void.** A read is void, never re-pointed, if its record differs from the freeze.
- **Order (E said P-DP first):**
  (1a) E's fresh P-DP dev read: live + dp_floor decoy, seeds 12001-12008, 900 ticks. Disclosed addition to E: the
  sabotage twin is read beside them (R2 needs it), nothing else;
  (1b) part (a) recalibration on the same freeze: P-EY T_ref, windows, R0;
  (2) H's open option, the P-DP difficulty line: proposed or declined in writing after (1), the level read on the
  OFF arm alone, on fresh dev seeds claimed on the board before the read, never on 12001-12008 and never on
  live. If adopted, its code lands and ONE second dated freeze line is written before (2)'s read; (3) runs under
  that second freeze. No other re-freeze is allowed;
  (3) amendment G's ONE P-LL attempt, seeds 12041-12048, `--ll-reopening FREEZE`. E's P-LL dev re-read is
  replaced by this attempt; there is no other P-LL dev read. The record is the committed path
  `docs/handoff/g6-dev-calibration-1205/ll_reopening.json`; the CLI refuses if it exists on disk or in any
  commit (the CLI runs `git fetch origin` first and refuses if it fails), and `ll_reopening` writes a started-marker there before
  its first read, so a crash mid-attempt spends the attempt (red built). The marker is committed and pushed
  before the first read is looked at, and again with the result.
- **Where:** Luan's PC through the coordinator (dev and counted runs never in the cloud), scratch NORD_HOME +
  SNDL_LIVE_HOME_GUARD=1 per run.
- **Disclosed:** the provisional P-DP dev read of 2026-12-05 (scratch merge at 469c7678) carries over no number.


- **Re-point, dated 2026-12-22 (the step this amendment named for after the combined landing):** the combined
  engine landing carrying PR 116 at a83af1b46 landed; main = **28dfb9291d64636bb6fc270803023e4a69a9e74e**
  (7dc5353b8 + its closing record). `LANDING_PIN` now names it. PIN_BLOBS was emptied of everything that landed
  and now holds ONLY PR 116's edits after a83af1b46 that are not instrument-allowlisted, each at its blob on PR
  116's merged head: `__init__.py` (REGIONS row g6_rem_v2_prereg), `engine/staged_sleep_bout.py` (rem_v2 stage,
  opt-in and RETIRED for new plans; v1 plans byte-identical; LIFECYCLE; drive-stage labels) and
  `gates/dormancy_gate.py` (the driver's retire row). All are behaviour-neutral on every v1 / live path
  (reds on PR 116). A G6 freeze written before this line is void against the new pin; none was written.
- **Re-point, dated 2026-12-24 (landing batches 1 to 6 are on main):** main = **19d081118fcf08d08872aa6ba9b2733ad2020f34**
  (batch 6's closing record). `LANDING_PIN` now names it and `PIN_BLOBS` is EMPTY, because every PR 116 edit is
  inside the pin. Unlike the first re-point, this one moves brain code that is not PR 116's (engine, growth,
  readout, plasticity and reservoir: `git diff --stat 28dfb9291 19d081118 -- src`), and nothing here claims those
  changes are behaviour-neutral. So no earlier dev number carries over: every read in the order above is taken
  fresh on this pin. A G6 freeze written before this line is void against the new pin; none was written. If a
  later landing moves a pinned path before the freeze, the pin moves again by its own dated line.
- **When the freeze is written, dated 2026-12-24 (reviewers A and B, jointly):** part (a) is frozen ONCE, after
  landing batch 11 is on main: the pin moves there in one dated line, then `--write-freeze`. If batch 11 has not
  started its battery by 2026-12-28, the pin is batch 10's closing record. After the freeze the pin stays,
  whatever lands later; results name that build, and a claim about a later main needs the full read there. Until
  the freeze, no G6 seed is read. Part (b) gets its own later pin. Each run record also carries `end_state`, one
  sha of the attractor, the lifelong learner and the grower's model at full precision (in the run digest, so R0's
  repeat check covers it; read by no decision).

- **Re-point, dated 2026-12-26, the one the line above names (landing batch 11 is on main):** main =
  **0a63fdfd5842987ea8d85689590f226b77c50ea2** (batch 11's closing record). `LANDING_PIN` now names it;
  `PIN_BLOBS` stays EMPTY. Batches 7 to 11 move engine, growth, readout and faculty code
  (`git diff --stat 19d081118 0a63fdfd5 -- src`), not claimed neutral; `native/`, `sleep/` and G6's instruments
  are unchanged by them. No G6 seed was read under an earlier pin, and no freeze was written before this line.
  The runs use a checkout of their own at this pin, so later landings (batch 12 changes `engine/brain.py`) do
  not touch them. Steps (1a) and (1b) run through `g6-dev-calibration-1226/run_dev.py.txt`, which only starts the
  pinned CLI and reports; R0's second live run is on 12001 and 12002.

- **FREEZE, dated 2026-12-26 (before any G6 seed under this pin):** `g6-dev-calibration-1226/freeze.json`,
  written on the PC by `--write-freeze` in a checkout of 18a5b1af5: pin 0a63fdfd5, instrument digest
  59544e917c5c, the PC's own native build e151f3cc. (Sent with Windows line endings, committed with LF: same
  values.) Reviewers A and B said yes to (1a) and (1b) with `run_dev.py.txt`, with these conditions: a new, empty
  output folder; default seeds and ticks; one fixed OMP_NUM_THREADS; the script unchanged until its
  `result.json` exists; no finished run deleted or rerun; an errored run reported before it is started again;
  all 26 records and the schedules committed whatever they show; no P-LL count quoted from them. A false R0,
  incomplete window, sabotage shortfall, zero floor call or `t_ref_holds` false goes to both before step (2).
  Name only: the script was `run_dev.py` at 561cc989f, the commit the PC runs from; it is `run_dev.py.txt` here
  because the P4c ratchet counts Python files under docs. Only its docstring's file name differs.
  12001-12008 were read as dev seeds in December 2026 on older heads; they are read again here as dev, as E says.

- **RESULT of (1a) and (1b), 2026-12-26 (dev, exploratory; nothing decided from it):** 26 of 26 runs on the PC in
  one start, no error, one job, OMP_NUM_THREADS 2, under the freeze above; HEAD 561cc989f and a clean status
  before and after. All records: `g6-dev-calibration-1226/runs/` (LF endings here; `SHA256SUMS.txt` is of the
  PC's bytes, so only `result.json` differs from it). Recomputed from the records: equal to `result.json`.

  | seed | live | decoy control | sabotage twin | P-EY held-out total |
  |---|---|---|---|---|
  | 12001 | 1248 | 700 | 1164 | 1070 |
  | 12002 | 1260 | 420 | 1188 | 1060 |
  | 12003 | 1248 | 420 | 1164 | 1108 |
  | 12004 | 1260 | 561 | 1186 | 1057 |
  | 12005 | 1260 | 420 | 1176 | 1081 |
  | 12006 | 1236 | 420 | 1152 | 1111 |
  | 12007 | 1260 | 419 | 1188 | 1064 |
  | 12008 | 1260 | 665 | 1175 | 1076 |

  P-DP counts are of 1260. The P-DP instrument can see on this pin: live is off chance (420) on every seed, above
  the control (C4, t = 17.6) and above the twin (R2, t = 37.6), against the bar 1.895. T_ref holds (1111, seed
  12006), every window is complete, R0 is equal on 12001 and 12002, no sabotage shortfall, no blind seed, floor
  calls 147 to 149, one Python, torch and machine. None of the reviewers' stop conditions is met.
  Disclosed: every count in the table equals the provisional read's at 469c7678. That read also had the OFF arm,
  equal to live on all 8 seeds; OFF was NOT read here. If that still holds, 3 of 8 seeds are readable (12001,
  12003, 12006), fewer than the 5 needed, so P-DP's benefit half would read INCONCLUSIVE at this difficulty.
  Live records also hold P-LL counts; none is quoted (amendment G's attempt is the only P-LL dev read).
  Added after both reviewers accepted it, 2026-12-26: live's only misses are on night 2 (24, 24 and 12 of 36 on
  12001, 12003, 12006), about 100 ticks before the pruner first removes anything (ticks 142 to 161, night 7).
  The twin's misses are on nights 7 to 11, after it acted. See amendment L.

## J. Which work count the mask-search verdict judges (DATED PRE-DATA AMENDMENT, 2026-12-17; r4 after reviewers A+B rounds 1-3)

PR 89 added `GrownReturnPort.prune_pending`, which calls `grown_code._psp` per carried arrival per event to
drop arrivals no later read can feel. Part (b)'s `WorkCounter` counts those calls APART (`bookkeeping_ops`).

- **Ruling text:** 2.4's net savings ("per-tick compute saved x H - (search + restart compute)") is read on
  **forward-step `ops` only**. This extends A11's forward-step definition (registered for part (a)'s E) to
  2.4's "per-tick compute", which 2.4 does not itself define: a choice made here, pre-data. `bookkeeping_ops`
  is not counted in 2.4's search + restart cost either.
- **Reported, never judged (built):** every arm's `ArmResult.bookkeeping_per_tick` and every `seed_row` entry
  carry it beside `work_per_tick`; `decide_b` never reads it. Bookkeeping CAN differ by mask (it follows the
  answer that sends the return packet: posed_problem `_pose`, grown_code `apply` appends `pending` only for
  the matching source), so every seed row flags `bookkeeping_differs` per arm against no_prune (None when
  either side is unmeasured, never read as "same"). `run_bound_instance` refuses a G6 binding whose meter
  recorded no bookkeeping for an arm's mask. That refusal fires after the instance's judgment rows are
  written, so it voids the whole instance (its judged rows count toward nothing); it is a meter fault, not a
  verdict.
- **Also disclosed, pre-data:** `grown_code._drive`'s afferent term (line 83) evaluates `_psp` for return
  arrivals at weight 0.0 (the base term at line 80 skips zero weights), through pending arrivals on a
  non-neutered read and delivered rows, whenever the target unit is active. That is executed work and stays
  in `ops`; so a mask over return synapses alone can show no work saving on this implementation.
- **Losing form, recorded:** judge `ops + bookkeeping_ops`. Strongest case: bookkeeping runs every event, is a
  real cost at scale, and does vary with the mask. Why it loses: it is not a forward step, 2.4 and A11 name
  forward compute, and a mask changes it only through the answer, not through the units it removes.
- **Reds:** `test_the_work_meter_puts_the_kernel_and_the_return_port_back_on_exit`;
  `test_reads_are_repeatable_and_silencing_every_unit_removes_all_kernel_work`;
  `test_amendment_j_every_arm_row_carries_its_bookkeeping_beside_its_work`;
  `test_amendment_j_a_dead_bookkeeping_meter_refuses`;
  `test_amendment_j_bookkeeping_is_reported_in_the_row_and_never_judged`;
  `test_seed_row_maps_a_run_instance_result_to_decide_b_s_row` (`bookkeeping_differs` None when unmeasured).

### Ruling on I and J (2026-12-17, reviewers A+B, three rounds)

Round 3: reviewer A, I CONFIRM WITH CHANGES (refuse a second extension or check the imported one; recompute
build_fp at freeze; marker pushed before the first read), J CONFIRM (note the dead-meter refusal voids the
instance). Reviewer B, I CONFIRM WITH CHANGES (build_fp at freeze; imported extension is the sidecar's;
CRLF in the digest; `-z`; pycache/sitecustomize scope; fetch inside the one attempt), J CONFIRM. All folded
in r4 as written above, with reds (`second_ext`, `loaded_elsewhere`, `space_name`,
`test_the_freeze_recomputes_build_fp_and_refuses_a_stale_sidecar`,
`test_red_amendment_g_refuses_when_it_cannot_fetch`). Under Luan's standing rule (2026-12-05 08:39Z) both
amendments stand as recommended; nothing is read until the PC writes the freeze.

## K. The search proposes only closed masks (DATED PRE-DATA AMENDMENT to A13, 2026-12-17; reviewers A+B chose P)

Choice record: `docs/handoff/G6-CLOSED-SEARCH-CHOICE-1217.md`. Both reviewers picked P (projection) over R
(reject open proposals), with seven conditions, each built:

1. ONE deterministic projection, `joint_mask_search.closure`, used by every arm (greedy, incumbent, random,
   SA; no_prune is the full mask, already closed) through `Meter.propose`. It is the DOWNWARD closure: the
   proposal's off decisions are kept, an off unit's active readers (and theirs) go off, and a unit whose
   active descendants leave the domain is pinned on (no closed mask can switch it off). It never turns an
   unpinned unit on. Reds: idempotent, always closed, and the largest closed mask switching off everything the
   proposal does (brute force over a 5-element fixture).
2. Every proposal logs its raw size beside its projected size and the bits changed (`Meter.proposals`); each
   arm reports `projection` = proposals, share changed, mean change, no-ops, mean raw and projected size.
3. Only the projected mask is costed, evaluated, judged, digested and saved; the raw proposal is report-only.
4. Greedy: removing a unit removes its subtree (bits changed + 1 = subtree size, logged per step); equal-cost
   ties keep `select_unearned`'s order, lowest element index first. A pinned unit's removal projects back to
   the current mask: a charged no-op, scored infeasible.
5. SA accepts or rejects on the projected mask's cost; a move that projects back to the current mask is a
   no-op charged to B (not evaluated), counted in `noops`; the schedule still cools.
6. Random's effective keep-rate = mean projected size / n, reported per run. Arms are compared at EQUAL
   EVALUATIONS (B), not at equal nominal keep-rate q.
7. No current result changes: no linked unit is admitted, so every projection is the identity today (the
   module self-checks print the same numbers as before; red: identity problems report zero changes and no-ops).
   This amendment precedes any run on a linked population. `SILENCING_SITES["...joint_mask_search.py::_masked"]`
   is flipped to True: `_masked` refuses an open mask (red).

**K, reviewer B's ruling on pinned units (2026-12-17): PIN ON, as built, with conditions (all built).** The
pinned set is computed ONCE per search (`BoundMaskProblem._plan`), recorded and digested with the run
(`run_bound_instance(...)["_pinned"]` = units + `canonical_digest`); pinned elements are outside the search
(excluded from every proposed/projected size and change count, so random's effective keep-rate denominator is
`free_elements`); a later call whose reader structure differs REFUSES ("reader set changed"), never re-pins.
Red: the pinned set equals exactly the domain units whose active subtree reaches outside the domain. Disclosed
refinement of B's wording ("units with an active reader outside the domain"): their active ANCESTORS in the
domain are pinned too, because switching an ancestor off would force the pinned unit off (`closure` now refuses
such a caller-supplied pinned set instead of switching a pinned unit off).
B confirmed the wider set (2026-12-17 23:48Z) and added: every instance records the pinned count beside the
domain's unit count (`pinned_record`: count, domain_units, share), and when more than half the units are
pinned (`PINNED_NEAR_TRIVIAL` 0.5) the record carries `near_trivial: true`, read as a close-to-trivial search,
not a full one. Built, with reds.

## L. P-DP: a seed is readable only after the pruner has acted; no harder cue (DATED PRE-DATA AMENDMENT, 2026-12-26; reviewers A and B asked for both parts; 12011-12018 NOT READ)

- **The harder P-DP level (amendment H's open option, step (2) of amendment I) is DECLINED.** The builder leaned
  to cueing 1 neuron of 6 instead of 2. Both reviewers showed it would mislead: live recall is 36 of 36 from
  night 3 on, on every dev seed, and a bare attractor net without pruning also reaches 36 of 36 with a
  1-neuron cue after a few more stores (A: night 3; B: the 8th store, 20 seeds; no brain, no G6 seed). A harder
  cue adds only misses from before the pruner acts, calls every seed readable, and ends in a false "no benefit".
- **Amendment H (b) had the same hole at today's cue, and it is closed here.** It called a seed readable on ANY
  miss in the window. On the dev runs every live miss is on night 2, before the first removal, where OFF must
  equal live. At 3 readable seeds in 8, five or more of eight come up about 1 time in 7, and P-DP would then
  read RETIRE-OR-EXEMPT for no reason. New rule (`sleep_pruner_census.dp_readable`): a seed is readable only if
  live or OFF is below 36 of 36 at a window reading taken AFTER that seed's first removal in the LIVE arm (used
  for both arms, never the OFF arm's). No removal: not readable. The tick of each night reading is recorded
  (`ArmRun.night_ticks`), not inferred. The minimum of 5 seeds, the per-n bars and the all-eight read beside it
  stay. R2, C4, R4 and E stay on all eight seeds. Reds in tests/test_g6_campaign_a.py; two fail under the old rule.
- **Expected end, written before the read:** P-DP INCONCLUSIVE: no harm shown, benefit untested. "No harm shown"
  then means on recall that is at its ceiling once the pruner acts. The twin does lose on nights 7 to 11, so the
  read can see harm. INCONCLUSIVE counts toward nothing and carries the owed row in G6-BATTERY-OWED.md.
- **In the same freeze, so that no third one is needed** (the builder's addition, for the reviewers):
  - P-LL's level is read from amendment G's committed attempt record (`ll_level`): LEVEL PINNED gives the level,
    anything else leaves P-LL REFUSED as today. Every arm then reads the held-out set at that level with G's
    mixture, and records the level. No code changes after the attempt, whatever it shows.
    The attempt's marker and record now carry `landing_pin` (reviewer A: they did not, and amendment I voids a
    record without it); a record without this pin gives no level.
  - The attempt takes seconds, so its marker cannot be committed on its own while it runs. Instead the PC sends
    the finished record unopened with its sha256, and it is committed and pushed before anyone reads it.
  - Beside every P-LL number from here on: amendment G's three disclosures, and that the level is chosen on the
    highest-utility twin alone. The random twin is not checked at that level, so P-LL can still end REFUSED in
    the counted read, and that is no reason for another level (reviewer B).
  - `g6_posed_binding.LEFT_OUT`, re-read after the pinned P-DP dev read: all seven stay out. The attractor's
    reason no longer says its red is provisional; no old task binds its read. It is read again before part (b).
- **The one second freeze** amendment I allows is written after both reviewers have read this change, before step
  (3). The pin does not move. The (1a) and (1b) records stay valid under the first freeze: they were read under
  it, the brain is the same, and nothing here changes what a run does except the fields it records.
- **SECOND AND LAST FREEZE, dated 2026-12-26 (before step (3)):** `g6-dev-calibration-1226/freeze-2.json`, written
  on the PC by `--write-freeze` in a clean checkout of 67ff6fa1b: pin 0a63fdfd5, instrument digest 11c17316982a,
  build_fp 9928c813e5e4, native module e151f3cc7f15. Reviewers A and B both said yes to that head for the freeze
  and for the one P-LL attempt under it. sha256 of the PC's bytes (CRLF) 8eab4844ae82, as committed (LF)
  b2e3b0fc71d2.
- **P-LL ATTEMPT, RESULT, dated 2026-12-26 (step (3); it cannot be repeated):** LEVEL PINNED at sample noise 0.50.
  One start on the PC at c28235112, exit 0, 04:25:41Z to 04:25:46Z. The record and the output were committed and
  pushed (0e16f13ba) before anyone read them. sha256 of the record: PC bytes 3fc12386a198, as committed (LF)
  2b157e2a5ea6. At 0.50 the highest-utility twin scores 95 to 107 of 120 on 12041-12048 (cut 108; at 0.40 every
  seed is above it) and the live arm 103 to 114 (floor 72). What this does and does not show:
  - It shows only that the instrument can see a prune that keeps the rarer prototype. It is not a capability result.
  - The construction was changed AFTER a first REFUSED, and the new mixture favours whichever arm keeps the
    frequent mode.
  - It is the instrument's held-out set, not the brain's own retention number.
  - The random twin was not checked at this level, so P-LL can still end REFUSED in the counted read.
- **The counted read's driver, dated 2026-12-26 (before 12011-12018):** `g6-dev-calibration-1226/run_counted.py.txt`
  runs `campaign_a` over the pinned CLI, 76 runs, and refuses a run whose freeze or P-LL level is not the one above.
  A stopped read may go on with the same command; every start is recorded and no verdict is formed before the last
  run. It starts only after reviewers A and B have read it.
- **R4's power, and what "R4 not met" may say, dated 2026-12-26 (reviewer A; before 12011-12018):** at noise 0.50
  the P-LL live-minus-OFF difference has an SD of 1.9 items of 120 (reviewer A, 64 seeds outside G6's block, noise
  only, no mean or sign printed). With 8 seeds and the one-item margin, a pruner that does NO harm meets R4 only
  38 times in 100; power .8 needs about 23 seeds. The code reads "R4 not met" as RETIRE-OR-EXEMPT. So, for all
  three pruners: if R4 is not met, "harm" is said only if OFF beats live at t > 1.895 on the same 8 seeds.
  Otherwise the row is INCONCLUSIVE, "harm not excluded", whatever word the code prints, and nothing is retired
  for it (P8 item 4). The driver lists that t for each pruner as `off_beats_live`. Reviewer B agrees, with an SD
  of 2.3 items (96 standalone seeds, only the SD printed): R4 is then met 3 to 4 times in 10, and .8 needs about
  24 to 32 seeds. P-EY's power is not known. B's additions, for all three pruners:
  - "R4 met but neither R3 nor E" has the same gap ("no benefit" from 8 seeds). It retires nothing by itself; it
    goes to A and B with the bound on the benefit.
  - RETIRE-OR-EXEMPT is never quoted alone: this line's reading and the OFF-over-live t stand beside it. An
    INCONCLUSIVE row gets a dated owed row with the number of seeds it needs.
- **Restarts of the counted read (reviewers A and B):** only after a stop from outside (power, memory, sleep), with
  the same command, OUTDIR, HEAD and OMP_NUM_THREADS=2 (the driver refuses another HEAD or thread count). Nothing in
  OUTDIR is opened, edited or deleted before result.json exists; files are only counted. A refusal by the driver,
  the same run failing twice, or more than one row in `hosts` stops the read and goes to the reviewers. starts.txt
  and all 76 records are committed, with the reason for each stop.
- **PART (a) COUNTED READ, RESULT, dated 2026-12-26 (author's reading; reviewers A and B recount it):** 76 runs on the
  PC at 8c5116b24, one start, exit 0, 04:41:05Z to 07:02:30Z; all records committed (297bec0f3) before anyone read
  them: `g6-dev-calibration-1226/counted/`. R0 equal on 12001 and 12002. 12011-12018 are spent.
  - **P-DP: INCONCLUSIVE**, as expected. Live equals OFF on every seed (R4 met, no harm shown on recall that is at its
    ceiling once the pruner acts); 0 of 8 seeds readable, so the benefit is untested. R2 t = 37.3, C4 t = 18.6.
  - **P-LL: harm, by the line above.** OFF beats live at t = 4.20 (bar 1.895): 3, 2, 4, 2, 5, 3, 3, -1 items of 120,
    mean 2.6 (95% interval 1.1 to 4.1). Both twins lose (R2 t = 2.77, random t = 8.68). Live does about half of
    OFF's work (E met), which does not save it, because R4 is not met. The code's word is RETIRE-OR-EXEMPT; nothing
    is retired or exempted by this line. At noise 0.50, level read from record sha256 2b157e2a5ea6 in every arm.
    It is the instrument's held-out set, not the brain's own retention number; the construction was changed AFTER a
    first REFUSED, and its mixture favours whichever arm keeps the frequent mode; the random twin was not checked
    when the level was chosen; a passing R2 shows only that the instrument can see a prune that keeps the rarer
    prototype.
  - **P-EY: REFUSED, by a fault in the instrument, not a finding.** `_ey_neuter` and `_ey_sabotage` (2026-10-06) do
    not take the `protect` argument the grower has passed since e0478c561 (2026-12-05). Each refit in those two arms
    raised TypeError and the sleep tick swallowed it: 175 times per arm in run-log.txt, 0 refits measured. Shown
    again on reds seed 12031, 300 ticks: 0 of 7 refits as is, 7 of 7 when the replacements take `protect` and set
    `self.pruned`, as the real method does. No earlier dev run used these arms, so nothing caught it. P-DP and P-LL
    are read from other arms. Apart from that, live seed 12015 measured 20 of 22 refits (none at ticks 20 and 40),
    which would also refuse P-EY.
- **Reviewers A and B, jointly, 2026-12-26, after recounting all 76 records:** every row above stands. P-DP
  INCONCLUSIVE with its owed row in G6-BATTERY-OWED.md. P-LL: harm stands (t 4.20, and t 2.60 past the one-item
  margin); they recommend RETIRE to the owner, with a dated exemption as the other option. Limits to say with it:
  three synthetic tasks, noise 0.50, 14 units, no claim at a larger scale; the pruner saves little; a brain that
  already pruned gets nothing back. P-EY: REFUSED; repaired by amendment M.

## M. P-EY: the arms repaired, and a dev check before any new read (DATED PRE-DATA AMENDMENT, 2026-12-26; ruled jointly by reviewers A and B; 12021-12028 NOT READ and shut)

Why: section L's counted read left P-EY REFUSED because both P-EY arms broke on the grower's `protect` argument and
the sleep tick swallowed it. No P-EY difference between arms has been read on any seed.

- **(a) A broken arm cannot read as a result.** `run_arm` raises if the brain counted any swallowed sleep fault
  (`Brain._sleep_faults`), so the CLI writes no record and the driver stops. Every arm now runs on a real brain in
  the tests (seed 12031, 160 ticks), and the old signature is a red. This holds for all nine arms.
- **(b) The arms.** OFF takes the real method's nothing-to-drop exit and pays no scoring. The twin replaces only the
  CHOICE inside the real `prune_unearned` (the units whose removal costs the most training-row error), so guard,
  survivor mask, signs and re-solve are the grower's own, and it spares `protect` units as live does. A removal is a
  cut the grower ADOPTED (`ArmRun.ey_cuts`), never a trial copy of the answer ladder or a cut on a model it did not
  keep. The twin's count is keyed by the grower's tick, and any mismatch with live refuses the seed.
- **(c) INERT only if NO seed removes anything** (`decide_pruner`, all three pruners). Seeds without a removal are
  listed. Before, one was enough, and 12014 had none for P-EY. No verdict in section L changes: every seed removed
  something for P-DP and P-LL.
- **(d) Which refits score.** Those measured in all three arms, with the same held-out count. Missing in all three is
  allowed; missing in only some, or a different held-out count, refuses the seed. At least 18 common refits.
- **(e) The dev check, one time:** live, OFF and the twin on 12001-12008 (`run_ey_dev.py.txt`, 24 runs) under a new
  freeze, `freeze-3.json`, on the same pin. It prints the SD of live minus OFF, the seeds a harmless pruner would
  need to meet R4 at power .8, whether the twin loses, and refusals. No score, mean or sign of live minus OFF is
  printed or worked out from the records. This freeze is allowed by this amendment only.
    The SD and the count come from live and OFF alone, over the refits those two share; a refusal in the twin
    leaves only "the twin loses" unread (reviewer A). A restart only after a stop from outside; a run that raises
    goes to the reviewers. All 24 records and starts.txt are committed (reviewer B).
- **(f) The reserve 12021-12028 opens only if** the twin loses there AND both reviewers see power .8 at a seed count
  we can afford, by a further dated line. Otherwise P-EY ends INCONCLUSIVE with a dated owed row.
- **Expected end, written before the check:** P-EY INCONCLUSIVE. The margin is 1 item in 1111, so an SD of only 0.5
  percentage points already needs about 190 seeds. The twin may also not lose: on seed 12031 live cut 4 units in
  900 ticks and the twin did not score below it (looked at for this one bit only).
- **How it closes (reviewers A and B, 2026-12-26):** if the count is about 100 or more, or the twin does not lose,
  P-EY ends INCONCLUSIVE and the reserve stays shut, with a dated owed row that gives the SD, the seed count and
  whether the twin lost. The row says "harm not measured", never "harmless" or "no benefit".
- **What a null `twin_loses` means, dated 2026-12-26 (before the dev check; found by reviewers C and D, ruled by A
  and B):** the twin can miss live's number of cuts through no fault in the arm: after different cuts its growth
  gate can be shut where live cut (12031, 3 short), or it has too few units it may cut (9902, 1 of 3 cut). It missed
  on 2 of C's 3 seeds, so this end is EXPECTED before the run. `twin_loses` null means the twin was not shown to
  lose. P-EY then closes INCONCLUSIVE like "does not lose", whatever the seed count. The check still runs as frozen
  at 59ded8b82, for the SD and the seed count, which use only live and OFF.
  - The owed row then says the twin could not be matched on seeds N, not that it failed to lose; for each such seed,
    the reason (gate shut, or too few units) and how many cuts it fell short; and the SD, the seed count, the date
    and the words "harm not measured".
  - Before any later P-EY read, A and B rule how a twin that cannot match live's cuts is handled. That rule is
    written from how the gate and the units work, and tried on exposed seeds outside 12001-12008. Nobody looks up
    whether the twin did better or worse on these eight before it is signed.

## N. P-LL retired on the live site (OWNER DECISION, 2026-12-26; after section L's counted read)

The owner chose "Switch it off (recommended)" on a card with two options (the other: a dated exemption to
2027-02-28), after reviewers A and B jointly recommended it. P3 disposition 2.

- **What changes:** `Brain._ll` is built with `prune=False`. The class, its `prune` option and its own self-check
  stay. The learner ends its three tasks with 12 units instead of 6. The joint note and the owner's card said 14:
  that is wrong. It is the number of units the PRUNING brain grows in all, because it grows some again.
- **What bounds it now:** three fixed tasks, each learned once. `budget` is read by nothing while the prune is off.
  An open-ended task stream on this learner would need a bound again, decided then.
- **What it does not do:** a brain that has learned its three tasks gets nothing back: it restores with 6 units and
  stays there. One saved after one or two tasks ends with 12, because the replay regrows the cut units (reviewers C
  and D). The change acts from the next start on this code. The record's format is unchanged.
- **The G3 T0 baseline:** all 21 of its runs hold `lifelong_units` 6. `tests/test_grower.py` admits exactly 6 to 12
  for that key's two copies; the capture is not retaken.
- **Limits of the evidence:** three synthetic tasks, noise 0.50, the instrument's held-out set, 8 seeds, no claim at
  a larger scale.
- **The other site is untouched:** `faculties/wholistic_loop.py` builds its own consolidator, with its own prune, for
  its A-B-C demo at birth. Section L did not read it.
- **The instrument:** `P-LL` stays in the census, so on this code its live arm removes nothing and it reads INERT,
  not as a new result. Section L's records stay readable at their own head and pin. The test that compares a real
  brain with the attempt's sweep now turns the prune on for itself.

## O. Amendment M's dev check moves to the cloud (DATED PRE-DATA AMENDMENT, 2026-12-28; IN FORCE: reviewers A and B both confirmed r1, 7151e0f65, at 02:33Z)

Why: the owner asked on 2026-12-28 to "Run as much as you can on the cloud". Section M(e) allows one freeze only
(`freeze-3.json`, the PC's native build), and a cloud run refuses under it. So the move needs this amendment.

- **What changes:** the machine and its freeze. `freeze-4-cloud.json` has the same pin and the same instrument digest
  as `freeze-3.json`; `build_fp` and `pyd_sha256` are the cloud container's Linux build. Head 59ded8b82,
  `run_ey_dev.py.txt`, seeds 12001-12008, the arms, 900 ticks and one job at a time are unchanged.
  `OMP_NUM_THREADS=2`, as in the counted read.
- **The brain must have the PC's trained perception files.** `eprop_nmnist.pt` and `eprop_shd.pt` are kept out of
  git, so a fresh container has none, and the brain falls back to its simple senses without stopping. The first text
  of this section (10e655862) was measured in that state, by my mistake: P-EY's pooled refit score was then 27 to 32
  percentage points below the PC's on three of four spent seeds. `preflight_cloud.py.txt` refuses unless all four
  files have the PC's sha256 and a brain built here reports the tier `eprop-snn`.
- **One container (reviewer A).** All 24 runs are made in one container. The preflight writes the processor, numpy, its
  maths library with the core type it chose, and the thread count to `machine.json`. If the container is lost
  midway, nothing is finished elsewhere: stop, and go to A and B.
- **One result (reviewers A and B).** This is the ONE dev check. Before the first run, the coordinator passes on the
  keeper's word that the PC never started it and has taken it off its list; the time of that word is written here.
  If the PC did start it, this section is void. THE WORD, checked 2026-12-28 02:32Z: no sign that it ever started
  (none of its output files outside the counted run's folder and one old test folder, no command in the keeper's
  history), and it is off the PC's list for good.
- **The cloud repeats itself with the files in place (reviewer A):** 12013, live arm, run again in the working container
  before the first of the 24: the record is byte-identical.
- **How close the two machines are, with the files in place** (live arm only, spent seeds 12011, 12013, 12016, 12018;
  no difference between arms looked at). P-DP, P-LL, P-LAKE and P-SR removals, the P-LL level and scores, nights
  and night ticks equal the PC's records on all four. P-EY's refit scores are equal on 12011 and 12018. On 12013
  and 12016 most refits differ (19 and 18 of 22), by up to 15 and 25 points on one refit, and the pooled score by
  -3.2 and +2.9 points. P-EY units cut, cloud and PC, seed by seed: 36 and 36, 9 and 9, 11 and 7,
  1 and 1. If the SD we get is about that size, the choice of machine moves the score as much as pruning might, and
  that is said beside the count (reviewer B). It changes no rule.
- **What the result may be used for:** it plans a P-EY read made in the cloud, on the same recorded facts, or a new dev
  check. It opens nothing for the PC. The owed row names the platform and says "harm not measured, on either
  machine": the live brain runs on the PC.
- **Unchanged:** every closing rule of section M, the expected end (INCONCLUSIVE), what nobody works out, the shut
  reserve 12021-12028, and that no error is rerun. The 24 records, `starts.txt`, `machine.json` and `result.json` are
  committed and go to A and B before the owner.

### O's result: P-EY closes INCONCLUSIVE (2026-12-28; recomputed and accepted by reviewers A and B)

24 runs in one container, one start (02:43:15Z), no error; records in `g6-dev-calibration-1226/ey-dev-1228/`
(ad9551e9e). SD of live minus OFF 0.0287 (2.9 percentage points); 6,306 seeds for a harmless pruner to pass R4 at
power .8; no refusal between live and OFF; `twin_loses` null. No mean or sign was worked out by anyone.

- **P-EY: INCONCLUSIVE, "harm not measured, on either machine".** The reserve 12021-12028 stays shut. The owed row
  is in `G6-BATTERY-OWED.md`.
- **Why the twin could not match** (a trace A and B allowed, twin arm only, both records byte-identical to the committed
  ones, `ey-trace-1228/`): 12001 at grower tick 240 (1 short), 12004 at 200 and 420 (2 short). At all three the
  growth gate was SHUT in the twin, so no prune ran there.
